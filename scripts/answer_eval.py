"""End-to-end RAG evaluation: ingestion config -> hybrid retrieval (top-k chunks + SQL lookup) -> LLM answer -> EM / F1 /
faithfulness. Answers the synopsis question "does the routed pipeline keep answer accuracy close to heavy-everywhere at a
fraction of the cost?" on generated answers, not only on retrieved evidence.

The generator (model, prompt, temperature 0, k) is identical for every config, so differences come from ingestion only.
Questions: a stratified sample (by page type, fixed seed) of the held-out TEST split; router fitted on the CAL split.

  # put GROQ_API_KEY=... in .env first (optional: GROQ_MODEL=openai/gpt-oss-20b; default qwen/qwen3.8-27b)
  # free tier (Dec 2026): 8,000 tokens/min and 1,000 requests/day per model, ~1,200 tokens per question -> ~7 answers/min
  PYTHONPATH=src:scripts python scripts/answer_eval.py                    # default: 300 questions x 6 configs
  PYTHONPATH=src:scripts python scripts/answer_eval.py --n 902            # whole test split
  PYTHONPATH=src:scripts python scripts/answer_eval.py --seconds 150      # stop after 150 s; re-run to resume (cache)
  PYTHONPATH=src:scripts python scripts/answer_eval.py --judge            # + LLM-as-judge faithfulness (1 extra call/answer)
  PYTHONPATH=src:scripts python scripts/answer_eval.py --backend lookup   # no API: plumbing test (answers = SQL lookup only)
Outputs: results/tables/answer_eval.csv, answer_eval_by_kind.csv, results/llm/answers_<model>.csv, cache in results/llm/."""
import argparse, collections, pathlib, time, sys
import numpy as np, pandas as pd
import pipeline as P, run_bench as R, generate as GEN
from router import LearnedRouter, plan

OUT = pathlib.Path("results/tables"); LLM_DIR = pathlib.Path("results/llm")
ALL_CONFIGS = ("uniform_fast", "uniform_medium", "uniform_heavy", "page_learned@15", "page_learned@30", "doc_learned@30")


class LookupOnly:
    """offline stand-in for the LLM, only to test the plumbing without an API key: answers with the SQL lookup value"""
    model = "lookup-only"; calls = hits = tokens = 0

    def chat(self, messages):
        txt = messages[-1]["content"]; m = txt.split("[table lookup] ")[-1].split("\n")[0]
        return GEN.NOT_FOUND if m == "no match" else m


def sample_questions(qa, n, seed=0):
    by = collections.defaultdict(list)
    for q in qa.values(): by[q["kind"]].append(q["id"])
    total = sum(len(v) for v in by.values()); n = min(n, total); rng = np.random.default_rng(seed); pick = []
    for k in sorted(by):
        m = max(1, round(n * len(by[k]) / total)); pick += list(rng.choice(sorted(by[k]), min(m, len(by[k])), replace=False))
    return sorted(int(i) for i in pick)


def config_levels(te, Gp, Cp, name):
    n = len(te["units"]); base = te["S"][:, 2].sum() - te["S"][:, 0].sum()
    if name.startswith("uniform_"): return [P.PATHS.index(name.split("_")[1])] * n, False
    kind, b = name.split("@"); B = int(b) / 100 * base
    return (plan(Gp, Cp, B) if kind == "page_learned" else R.doc_levels(te, Gp, Cp, B)), True


def retrieve(te, levels, qids, k):
    chunks, tables = [], []
    for r, l in zip(te["res"], levels): c = r["res"][P.PATHS[l]]; chunks += c["chunks"]; tables += c["tables"]
    idx = P.Index(chunks, tables, dense=False); out = {}
    for i in qids:
        q = te["qa"][i]; top = idx.search(q["q"], k); sv = idx.sql.lookup(q["q"])
        out[i] = dict(chunks=top, sql=sv, evidence=bool(any(P.ev(c, q) for c in top) or sv == q["gold"]))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--n", type=int, default=300); ap.add_argument("--k", type=int, default=5)
    ap.add_argument("--configs", default=",".join(ALL_CONFIGS)); ap.add_argument("--model", default=None)
    ap.add_argument("--seconds", type=float, default=1e9); ap.add_argument("--judge", action="store_true")
    ap.add_argument("--backend", choices=("groq", "lookup"), default="groq"); a = ap.parse_args()
    llm = LookupOnly() if a.backend == "lookup" else GEN.GroqLLM(model=a.model, cache_path=LLM_DIR / "cache.jsonl")
    t0 = time.time(); cal = R.load("cal"); te = R.load("test")
    rt = LearnedRouter().fit(cal["X"], cal["G"], cal["S"]); Gp, Cp = rt.predict(te["X"]); qids = sample_questions(te["qa"], a.n)
    configs = [c for c in a.configs.split(",") if c]; print(f"model={llm.model}  questions={len(qids)}  configs={configs}", flush=True)
    rows, done_all = [], True
    for cfg in configs:
        lv, prof = config_levels(te, Gp, Cp, cfg); ret = retrieve(te, lv, qids, a.k)
        sec = float(sum(te["S"][i, l] for i, l in enumerate(lv)) + (te["prof"].sum() if prof else 0)); n_done = 0
        for i in qids:
            if time.time() - t0 > a.seconds: done_all = False; break
            q = te["qa"][i]; r = ret[i]
            try: pred = GEN.answer(llm, q["q"], r["chunks"], r["sql"])
            except GEN.QuotaExhausted as e:
                print(f"\nSTOPPED: {e}\nAnswers so far are cached in {LLM_DIR / 'cache.jsonl'}; add another key (GROQ_API_KEY_2=... in .env) or re-run after the quota resets.")
                return
            s = GEN.score(pred, q["gold"], r["chunks"], r["sql"])
            if a.judge and not s["abstain"]: s["judge_supported"] = float(GEN.judge(llm, q["q"], r["chunks"], r["sql"], pred))
            rows.append(dict(config=cfg, qid=i, kind=q["kind"], question=q["q"], gold=q["gold"], pred=pred, evidence_retrieved=float(r["evidence"]),
                             sql_value=r["sql"], extraction_sec=sec, **s)); n_done += 1
        print(f"{cfg:18s} answered {n_done}/{len(qids)}  api_calls={llm.calls} cache_hits={llm.hits}  {time.time() - t0:.0f}s", flush=True)
        if not done_all: break
    if not done_all:
        print("time budget reached: re-run the same command to continue (answers are cached)"); return
    df = pd.DataFrame(rows); LLM_DIR.mkdir(parents=True, exist_ok=True); tag = llm.model.replace("/", "_")
    df.to_csv(LLM_DIR / f"answers_{tag}.csv", index=False)
    agg = dict(evidence_retrieved="mean", em="mean", f1="mean", correct="mean", abstain="mean", faithful="mean", hallucinated="mean", extraction_sec="first")
    if "judge_supported" in df: agg["judge_supported"] = "mean"
    summ = df.groupby("config", sort=False).agg(agg).reset_index()
    summ["reader_acc_given_evidence"] = df[df.evidence_retrieved == 1].groupby("config", sort=False).correct.mean().reindex(summ.config).values
    summ.insert(1, "model", llm.model); summ.insert(2, "n_questions", len(qids))
    sfx = "_lookup" if a.backend == "lookup" else ""; f1, f2 = OUT / f"answer_eval{sfx}.csv", OUT / f"answer_eval_by_kind{sfx}.csv"
    summ.to_csv(f1, index=False)
    df.pivot_table(index="kind", columns="config", values="correct", aggfunc="mean")[configs].to_csv(f2)
    pd.set_option("display.width", 200); print(summ.round(3).to_string(index=False))
    print(f"\napi calls {llm.calls}, cache hits {llm.hits}, tokens {llm.tokens}; wrote {f1} and {f2}")


if __name__ == "__main__": main()
