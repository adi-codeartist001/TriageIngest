"""Run TriageIngest on REAL documents and keep EVERY reading so you can look at it yourself.
(data comes from `python scripts/real_data.py ohr --docs 60`; this script uses data/real_cal and data/real_test)

  python scripts/real_eval.py                       # full run: extraction cache, routers, all configs, files + report
  python scripts/real_eval.py --llm --n 60          # also let the Groq LLM answer 60 test questions per config
  python scripts/real_eval.py --inspect "law_XYZ.pdf#3"   # open ONE page: features, router guess, what each path read, questions

Two routers are compared on the real test documents:
  real      = trained on the real calibration documents (the normal recipe);
  synthetic = trained on our generated corpus only (does it transfer to real documents?).

Everything lands in results/real/<tag>/ :
  summary.csv    one row per setup: evidence recall, time, share of pages per path, regret vs oracle
  pages.csv      one row per test page: the 11 profile features, hits and seconds per path, router guesses, chosen path, parse-F1 per path
  questions.csv  one row per test question: question, gold answer, found-or-not per setup, rank of the first correct chunk, top chunk
  report.md      all of the above in readable form plus worked examples (pages where heavy reading saved answers, and failures)
  answers.csv    (--llm) the LLM's answer to each question per setup
Evidence = a chunk of the RIGHT page that contains the gold answer text (see real_data.py)."""
import argparse, collections, json, pathlib, pickle, re, time
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
import pipeline as P, run_bench as R, real_data as RD
from router import LearnedRouter, plan, plan_random

DENSE = None   # set by --dense (fe-minilm | fe-bge | fe-e5): adds the dense list to the fused ranking
TOK = re.compile(r"[a-z]+|\d+(?:\.\d+)?"); PN = P.PATHS


def toks(s): return set(TOK.findall(s.lower()))


def f1_set(p, g):
    if not g: return float("nan")
    tp = len(p & g); return 0.0 if tp == 0 else 2 * tp / (len(p) + len(g))


def strip(c): return re.sub(r"^\[[^\]]+\]\s*", "", c)


def md(df, floatfmt=3):
    d = df.copy()
    for c in d.columns:
        if d[c].dtype.kind == "f": d[c] = d[c].map(lambda v: "" if pd.isna(v) else f"{v:.{floatfmt}f}")
    head = "| " + " | ".join(map(str, d.columns)) + " |\n|" + "|".join("---" for _ in d.columns) + "|\n"
    return head + "\n".join("| " + " | ".join(str(v) for v in r) + " |" for r in d.itertuples(index=False))


def load_syn_router():
    for p in ("artifacts/router.pkl", "router.pkl"):
        if pathlib.Path(p).exists():
            try: return pickle.load(open(p, "rb"))
            except Exception as e: print("could not load", p, e)
    return None


def run_config(te, levels, prof, k=5):
    """ingest the test set with these per-page paths, ask every question; returns metrics + one trace row per question"""
    chunks, tables = [], []
    for r, l in zip(te["res"], levels): c = r["res"][PN[l]]; chunks += c["chunks"]; tables += c["tables"]
    idx = P.Index(chunks, tables, dense=DENSE is not None); trace = {}; use = P.DEFAULT_USE + (("dense",) if DENSE else ())
    for q in te["qa"].values():
        top10 = idx.search(q["q"], 10, use); first = next((i + 1 for i, c in enumerate(top10) if P.ev(c, q)), 0)
        sv = idx.sql.lookup(q["q"]); sv = sv if sv is not None else idx.sql.llm_lookup(q["q"]); sql_ok = sv is not None and RD.norm(sv) == q["keys"][0]
        trace[q["id"]] = dict(found=int((0 < first <= k) or sql_ok), first_rank=first, sql=sv, sql_ok=int(sql_ok), top1=strip(top10[0])[:160] if top10 else "", top5=top10[:k])
    n = len(trace); sec = float(sum(te["S"][i, l] for i, l in enumerate(levels)) + (te["prof"].sum() if prof else 0)); lv = np.array(levels)
    m = dict(recall=sum(t["found"] for t in trace.values()) / n, chunk_recall=sum(0 < t["first_rank"] <= k for t in trace.values()) / n,
             sql_hit=sum(t["sql_ok"] for t in trace.values()) / n, mrr10=sum(1 / t["first_rank"] for t in trace.values() if t["first_rank"]) / n,
             sec=sec, pct_fast=100 * np.mean(lv == 0), pct_medium=100 * np.mean(lv == 1), pct_heavy=100 * np.mean(lv == 2))
    return m, trace


def text_gain(d, truth):
    """label from the page text instead of the questions: gain of path l = parse-F1(path l) - parse-F1(fast) against the true page text, scaled by
    the average number of questions per page so it is in the same unit (questions) as the question label and the budget trade-off stays comparable"""
    n = len(d["units"]); qpp = d["nq"] / max(n, 1); F = np.zeros((n, 3))
    for i, (u, r) in enumerate(zip(d["units"], d["res"])):
        t = truth.get((u["doc"], u["page"]))
        if t: F[i] = [f1_set(toks(" ".join(strip(c) for c in r["res"][p]["chunks"])), toks(t)) for p in PN]
    F = np.nan_to_num(F); return (F - F[:, [0]]) * qpp, F


def diagnostics(te, G, C, Tg=None):
    d = {}
    for l, nm in ((1, "medium"), (2, "heavy")):
        y = (te["G"][:, l] > 0).astype(int)
        d[f"auc_gain_{nm}"] = roc_auc_score(y, G[:, l]) if 0 < y.sum() < len(y) else float("nan")
        d[f"spearman_cost_{nm}"] = spearmanr(C[:, l], te["S"][:, l])[0]
        if Tg is not None: d[f"spearman_textgain_{nm}"] = spearmanr(G[:, l], Tg[:, l])[0]   # how well the predicted gain ranks the true text gain (all pages, with or without questions)
    return d


def inspect(units_by_id, d, rts, truth, pid):
    u, i = units_by_id[pid]; r = d["res"][i]; F = dict(zip(P.FEATS, d["X"][i]))
    print(f"\n=== {u['doc']}  page {u['page'] + 1}  (evidence type: {u['kind']}, {len(u['qids'])} question(s)) ===\nprofile features: " + ", ".join(f"{k}={v:.3g}" for k, v in F.items()))
    for nm, rt in rts.items():
        G, C = rt.predict(d["X"][i:i + 1]); print(f"router[{nm}]: predicted extra answers if medium/heavy = {G[0,1]:.2f}/{G[0,2]:.2f}; predicted seconds fast/medium/heavy = {C[0,0]:.3f}/{C[0,1]:.3f}/{C[0,2]:.3f}")
    print("measured seconds fast/medium/heavy:", np.round(d["S"][i], 3), "| questions answered by each path's text:", dict(zip(PN, d["L"][i].tolist())))
    for qid in u["qids"]:
        q = d["qa"][qid]; print(f"Q: {q['q']}\n   gold answer: {q['gold']}   (evidence type: {q['kind']}, answer form: {q['qtype']})")
    for p in PN:
        ch = r["res"][p]["chunks"]; print(f"\n--- {p.upper()} path read {len(ch)} chunk(s), {len(r['res'][p]['tables'])} table(s) in the SQL store, took {r['res'][p]['sec']:.3f}s ---")
        for c in ch[:3]: print("  •", strip(c)[:500].replace("\n", " "))
    t = truth.get((u["doc"], u["page"]))
    if t: print("\n--- GROUND TRUTH text of this page (first 700 chars) ---\n" + t[:700])


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", default="real"); ap.add_argument("--budgets", default="0.05,0.15,0.3,0.5,0.7")
    ap.add_argument("--llm", action="store_true"); ap.add_argument("--n", type=int, default=60, help="questions per config for the LLM answers")
    ap.add_argument("--show", type=int, default=6, help="worked examples in report.md"); ap.add_argument("--inspect")
    ap.add_argument("--opts", default="", help="comma list of pipeline switches to turn on for this run (e.g. headprefix,doctitle); results go to <tag>_<opts>")
    ap.add_argument("--dense", default="", help="fastembed model for the dense list: fe-minilm | fe-bge | fe-e5 (results go to <tag>_<model>)")
    ap.add_argument("--suffix", default="", help="extra label for the output folder (e.g. rerun)")
    ap.add_argument("--sql-tokens", type=int, default=400000, help="token cap for the llmsql switch")
    ap.add_argument("--labels", default="question", choices=["question", "text"], help="what the router learns its gain from on the calibration pages: question hits (default) or overlap with the true page text (results go to <tag>_textlabels)")
    ap.add_argument("--variant", default="", help="evaluate cache_<variant>.pkl (see refresh_cache.py); results go to results/real/<tag>_<variant>")
    a = ap.parse_args(); RD.install_real_evidence(); out = pathlib.Path("results/real") / (a.tag + (f"_{a.variant}" if a.variant else "") + ("_textlabels" if a.labels == "text" else "") + (f"_{a.opts.replace(',', '+')}" if a.opts else "") + (f"_{a.dense}" if a.dense else "") + (f"_{a.suffix}" if a.suffix else "")); out.mkdir(parents=True, exist_ok=True); t0 = time.time()
    import os
    P.OPTS.update(o for o in a.opts.split(",") if o)
    global DENSE
    if a.dense: DENSE = a.dense; os.environ["RAG_EMBEDDER"] = a.dense
    if "llmsql" in P.OPTS:
        import generate as GEN; P.SQL_LLM = GEN.make_sql_hook(GEN.GroqLLM(cache_path="results/llm/sql_cache.jsonl", max_tokens=150), a.sql_tokens)
    if a.variant: os.environ["TRIAGE_VARIANT"] = a.variant; print("variant:", a.variant)
    print("loading (first run reads every page with all three paths: this is the slow part, then it is cached)...", flush=True)
    cal = R.load(f"{a.tag}_cal"); te = R.load(f"{a.tag}_test"); n = len(te["units"])
    truth = {}
    for sp in ("cal", "test"):
        f = pathlib.Path("data") / f"{a.tag}_{sp}" / "truth.json"
        if f.exists(): truth.update({(t["doc"], t["page"]): t["text"] for t in json.load(open(f))})
    Tg_cal, _ = text_gain(cal, truth); Tg_te, _ = text_gain(te, truth)
    if a.labels == "text": rts = {"real": LearnedRouter().fit(cal["X"], Tg_cal, cal["S"]), "real_q": LearnedRouter().fit(cal["X"], cal["G"], cal["S"])}   # real_q = question-label control, same run
    else: rts = {"real": LearnedRouter().fit(cal["X"], cal["G"], cal["S"])}
    syn = load_syn_router()
    if syn is not None: rts["synthetic"] = syn
    if a.inspect:
        by = {u["id"]: (u, i) for sp in (te,) for i, u in enumerate(sp["units"])}
        by.update({u["id"]: (u, i) for i, u in enumerate(cal["units"])}); pid = a.inspect.replace("#", "#", 1)
        doc, pg = pid.rsplit("#", 1); pid = f"{doc}#{int(pg) - 1}"   # page numbers on the command line are 1-based
        if pid not in by: raise SystemExit(f"no such page; examples: {[u['id'] for u in te['units'] if u['qids']][:5]}")
        d = te if any(u["id"] == pid for u in te["units"]) else cal; inspect({u["id"]: (u, i) for i, u in enumerate(d["units"])}, d, rts, truth, pid); return
    print(f"\nREAL DATA  calibration: {len(cal['units'])} pages / {cal['nq']} questions | test: {n} pages / {te['nq']} questions | loaded in {time.time() - t0:.0f}s")
    qdf = pd.DataFrame(te["qa"].values()); print("\ntest questions by evidence type:", qdf.kind.value_counts().to_dict(), "| by domain:", qdf.domain.value_counts().to_dict())
    F = {k: i for i, k in enumerate(P.FEATS)}; noText = int(((te["X"][:, F["has_text"]] == 0)).sum()); print(f"test pages with NO text layer (scans/images): {noText} of {n}")
    print("\nWhat each reading path can find on the test pages (answers whose text appears on the right page):")
    print(pd.DataFrame({"path": PN, "questions answered": te["L"].sum(0), "of": te["nq"], "total seconds": te["S"].sum(0).round(1)}).to_string(index=False))
    base = float(te["S"][:, 2].sum() - te["S"][:, 0].sum()); budgets = [float(b) for b in a.budgets.split(",")]
    preds = {nm: rt.predict(te["X"]) for nm, rt in rts.items()}; diag = {nm: diagnostics(te, *preds[nm], Tg_te) for nm in rts}
    print("\nrouter diagnostics on the real test pages (AUC 0.5 = guessing, 1 = perfect; Spearman 1 = perfect time ranking):")
    print(pd.DataFrame(diag).T.round(3).to_string())
    rows, traces, chosen = [], {}, {}

    def add(name, router, bf, lv, prof=True):
        m, tr = run_config(te, lv, prof); m.update(setup=name, router=router, budget=bf); rows.append(m); traces[(name, router, bf)] = tr
        print(f"{name:14s} {router:9s} budget={'' if bf is None else format(bf, '.2f'):5s} recall={m['recall']:.3f} sec={m['sec']:7.1f} heavy={m['pct_heavy']:5.1f}% medium={m['pct_medium']:5.1f}%", flush=True)

    print("\nsetups (evidence recall = questions whose right-page chunk was retrieved, out of all test questions):")
    for nm, l in (("fast_everywhere", 0), ("medium_everywhere", 1), ("heavy_everywhere", 2)): add(nm, "-", None, [l] * n, prof=False)
    add("doc_rule", "-", None, R.heuristic_doc_levels(te))
    for rn in rts:
        G, C = preds[rn]
        for bf in budgets:
            lv = plan(G, C, bf * base); spent = sum(te["S"][i, l] - te["S"][i, 0] for i, l in enumerate(lv)); chosen[f"{rn}@{bf}"] = lv
            add("page_routed", rn, bf, lv); add("oracle", rn, bf, plan(te["G"].astype(float), te["S"], spent), prof=False); add("doc_routed", rn, bf, R.doc_levels(te, G, C, bf * base))
    G, C = preds["real"]
    for bf in budgets[1:4]:
        rs = [run_config(te, plan_random(C, bf * base, np.random.default_rng(s)), True)[0] for s in range(3)]
        m = {k: float(np.mean([r[k] for r in rs])) for k in rs[0]}; m.update(setup="random_pages", router="-", budget=bf); rows.append(m); print(f"random_pages (3 seeds) budget={bf:.2f} recall={m['recall']:.3f} sec={m['sec']:.1f}")
    S = pd.DataFrame(rows); orc = S[S.setup == "oracle"].set_index(["router", "budget"]).recall
    S["regret_vs_oracle"] = [orc.get((r.router, r.budget), np.nan) - r.recall if r.setup in ("page_routed", "doc_routed") else np.nan for r in S.itertuples()]
    S["sec_per_1k_pages"] = S.sec / n * 1000; S = S[["setup", "router", "budget", "recall", "regret_vs_oracle", "chunk_recall", "sql_hit", "mrr10", "sec", "sec_per_1k_pages", "pct_fast", "pct_medium", "pct_heavy"]]
    S.to_csv(out / "summary.csv", index=False)
    # ---- every page
    prow = []
    for i, u in enumerate(te["units"]):
        r = dict(page_id=u["id"], doc=u["doc"], page=u["page"] + 1, kind=u["kind"], questions=len(u["qids"])); r.update({k: round(float(v), 3) for k, v in zip(P.FEATS, te["X"][i])})
        for j, p in enumerate(PN): r[f"answers_found_{p}"] = int(te["L"][i, j]); r[f"sec_{p}"] = round(float(te["S"][i, j]), 4)
        for nm in rts: r[f"{nm}_router_pred_gain_heavy"] = round(float(preds[nm][0][i, 2]), 2); r[f"{nm}_router_pred_sec_heavy"] = round(float(preds[nm][1][i, 2]), 3)
        for key, lv in chosen.items(): r[f"path@{key}"] = PN[lv[i]]
        t = truth.get((u["doc"], u["page"]))
        for p in PN: r[f"parse_f1_{p}"] = round(f1_set(toks(" ".join(strip(c) for c in te["res"][i]["res"][p]["chunks"])), toks(t)), 3) if t else np.nan
        prow.append(r)
    pages = pd.DataFrame(prow); pages.to_csv(out / "pages.csv", index=False)
    # ---- every question
    qrow = []
    for q in te["qa"].values():
        r = dict(qid=q["id"], doc=q["doc"], page=q["page"] + 1, domain=q["domain"], evidence_type=q["kind"], answer_form=q["qtype"], question=q["q"], gold=q["gold"])
        for (name, rn, bf), tr in traces.items():
            if name in ("fast_everywhere", "medium_everywhere", "heavy_everywhere") or (name == "page_routed" and rn == "real"):
                key = name if bf is None else f"routed@{bf}"; r[f"found_{key}"] = tr[q["id"]]["found"]
        t = traces[("heavy_everywhere", "-", None)][q["id"]]; r["heavy_first_correct_rank"] = t["first_rank"]; r["heavy_top_chunk"] = t["top1"]; r["heavy_sql_value"] = t["sql"]; qrow.append(r)
    qd = pd.DataFrame(qrow); qd.to_csv(out / "questions.csv", index=False)
    print("\n" + S.round(3).to_string(index=False))
    # ---- LLM answers (optional)
    ans = None
    if a.llm:
        import generate as GEN
        llm = GEN.GroqLLM(cache_path=out / "llm_cache.jsonl"); rng = np.random.default_rng(0); ids = sorted(rng.choice(sorted(te["qa"]), min(a.n, len(te["qa"])), replace=False).tolist())
        mid = budgets[len(budgets) // 2]; setups = [("fast_everywhere", "-", None), ("heavy_everywhere", "-", None), ("page_routed", "real", mid)]; arows = []
        try:
            for key in setups:
                tr = traces[key]
                for i in ids:
                    q = te["qa"][i]; t = tr[i]; pred = GEN.answer(llm, q["q"], [strip(c) for c in t["top5"]], t["sql"]); s = GEN.score(pred, q["gold"], [strip(c) for c in t["top5"]], t["sql"])
                    arows.append(dict(setup=f"{key[0]}" + ("" if key[2] is None else f"@{key[2]}"), qid=i, question=q["q"], gold=q["gold"], pred=pred, evidence_retrieved=t["found"], **s))
                print(key, "answered", flush=True)
        except GEN.QuotaExhausted as e: print("LLM quota used up:", e)
        if arows:
            ans = pd.DataFrame(arows); ans.to_csv(out / "answers.csv", index=False)
            sm = ans.groupby("setup", sort=False)[["evidence_retrieved", "em", "f1", "correct", "abstain", "hallucinated"]].mean().round(3); print("\nLLM answers:\n" + sm.to_string())
    # ---- report.md
    L = [f"# Real-document run: {a.tag}\n", f"Calibration: {len(cal['units'])} pages, {cal['nq']} questions. Test: {n} pages, {te['nq']} questions. {noText} test pages have no text layer.\n",
         "## Setups (all numbers on the test documents)\n", md(S, 3), "\n## Router quality on real pages\n", md(pd.DataFrame(diag).T.round(3).reset_index().rename(columns={"index": "router"})),
         "\n## What each path can find\n", md(pd.DataFrame({"path": PN, "questions_answered": te["L"].sum(0), "of": te["nq"], "total_seconds": te["S"].sum(0).round(1)}))]
    if ans is not None: L += ["\n## LLM answers\n", md(sm.reset_index())]
    gain = pages.assign(g=pages.answers_found_heavy - pages.answers_found_fast).sort_values("g", ascending=False)
    L.append("\n## Worked example 1: pages where heavy reading saved answers (fast missed them)\n")
    for r in gain[gain.g > 0].head(a.show).itertuples():
        L.append(f"- **{r.page_id}** (page {r.page}, {r.kind}): fast found {r.answers_found_fast}, heavy found {r.answers_found_heavy} of {r.questions}; heavy cost {r.sec_heavy:.2f}s vs fast {r.sec_fast:.4f}s; real router predicted gain {r.real_router_pred_gain_heavy}. Inspect: `python scripts/real_eval.py --inspect \"{r.doc}#{r.page}\"`")
    L.append("\n## Worked example 2: questions that even heavy-everywhere missed\n")
    miss = qd[qd.found_heavy_everywhere == 0].head(a.show)
    for r in miss.itertuples(): L.append(f"- {r.doc} p{r.page} ({r.evidence_type}): *{r.question}*  gold = **{r.gold}**. Top chunk retrieved: \"{r.heavy_top_chunk}\". Inspect: `python scripts/real_eval.py --inspect \"{r.doc}#{r.page}\"`")
    L.append("\n## Reading the numbers\n- *recall*: share of questions whose answer text was in a retrieved chunk of the right page.\n- *regret*: oracle recall minus routed recall at the same spend (0 = perfect choices).\n- *router = synthetic* is the router trained only on generated documents; *real* is trained on the real calibration documents.\n- *parse_f1_* in pages.csv: overlap of words/numbers between what a path read and the page's ground-truth text.")
    (out / "report.md").write_text("\n".join(L)); print(f"\nwrote {out}/summary.csv, pages.csv, questions.csv, report.md" + (", answers.csv" if ans is not None else "") + f" | total {time.time() - t0:.0f}s")


if __name__ == "__main__": main()
