"""Calibrate router on data/cal, evaluate on data/test (disjoint docs, different seed). Outputs results.csv, per_kind.csv, pareto.png."""
import json, os, pathlib, pickle, time, collections, sys
import numpy as np, pandas as pd
from multiprocessing import Pool
from scipy.stats import spearmanr
from sklearn.metrics import roc_auc_score
import pipeline as P
from router import LearnedRouter, plan, plan_random

PN = P.PATHS


def load(split):
    D = pathlib.Path("data") / split; m = json.load(open(D / "manifest.json")); qa = {q["id"]: q for q in m["qa"]}
    units = [dict(id=f"{p['doc']}#{p['page']}", path=str(D / p["doc"]), doc=p["doc"], page=p["page"], kind=p["kind"], qids=p["qids"]) for p in m["pages"]]
    variant = os.environ.get("TRIAGE_VARIANT", "")   # e.g. "guard": uses cache_guard.pkl built by refresh_cache.py --variant guard
    cf = D / (f"cache_{variant}.pkl" if variant else "cache.pkl")
    if variant and not cf.exists(): raise SystemExit(f"{cf} not found: build it with  python scripts/refresh_cache.py {split} --variant {variant} --opts <options> --scope <digital|scan>")
    if cf.exists(): res = pickle.load(open(cf, "rb"))
    else:
        t = time.time()
        with Pool(2) as pool: res = pool.map(P.process, units, chunksize=6)
        pickle.dump(res, open(cf, "wb")); print(split, "extracted in", round(time.time() - t), "s", flush=True)
    X = np.array([r["feats"] for r in res]); S = np.array([[r["res"][p]["sec"] for p in PN] for r in res]); prof = np.array([r["prof_sec"] for r in res])
    L = np.array([[sum(P.local_hits(r["res"][p], [qa[i] for i in u["qids"]])) for p in PN] for r, u in zip(res, units)])
    G = L - L[:, [0]]
    return dict(units=units, qa=qa, res=res, X=X, S=S, prof=prof, L=L, G=G, nq=sum(len(u["qids"]) for u in units))


def evaluate(d, levels, with_prof):
    units, res = d["units"], d["res"]; chunks, tables = [], []
    for r, l in zip(res, levels): c = r["res"][PN[l]]; chunks += c["chunks"]; tables += c["tables"]
    idx = P.Index(chunks, tables, dense=False); ch = sq = hy = 0; mrr = 0.0; per = collections.defaultdict(lambda: [0, 0])
    for q in d["qa"].values():
        top10 = idx.search(q["q"], 10); top = top10[:5]; a = any(P.ev(c, q) for c in top); b = idx.sql.lookup(q["q"]) == q["gold"]
        mrr += next((1 / (i + 1) for i, c in enumerate(top10) if P.ev(c, q)), 0.0)
        ch += a; sq += b; hy += (a or b); per[q["kind"]][0] += (a or b); per[q["kind"]][1] += 1
    n = len(d["qa"]); sec = sum(d["S"][i, l] for i, l in enumerate(levels)) + (d["prof"].sum() if with_prof else 0)
    loc = sum(d["G"][i, l] for i, l in enumerate(levels))
    return dict(hybrid_recall=hy / n, chunk_recall=ch / n, sql_hit=sq / n, mrr10=mrr / n, total_sec=sec, local_gain=int(loc),
               frac_fast=np.mean(np.array(levels) == 0), frac_medium=np.mean(np.array(levels) == 1), frac_heavy=np.mean(np.array(levels) == 2)), {k: v[0] / v[1] for k, v in per.items()}


def doc_levels(d, Gp, Cp, budget=None):
    """doc-level: every page of a doc gets the same path"""
    docs = collections.OrderedDict()
    for i, u in enumerate(d["units"]): docs.setdefault(u["doc"], []).append(i)
    names = list(docs); Gd = np.array([Gp[docs[k]].sum(0) for k in names]); Cd = np.array([Cp[docs[k]].sum(0) for k in names])
    lv = plan(Gd, Cd, budget); out = [0] * len(d["units"])
    for k, l in zip(names, lv):
        for i in docs[k]: out[i] = l
    return out


def heuristic_doc_levels(d, thr=0.15):
    """synopsis-style rule on doc-level aggregate profile (no learning, no budget)"""
    docs = collections.defaultdict(list); F = {k: i for i, k in enumerate(P.FEATS)}
    for i, u in enumerate(d["units"]): docs[u["doc"]].append(i)
    out = [0] * len(d["units"])
    for k, ix in docs.items():
        X = d["X"][ix]; scan = np.mean((X[:, F["has_text"]] == 0) & (X[:, F["fmt_csv"]] == 0)); chart = np.mean((X[:, F["n_imgs"]] > 0) & (X[:, F["has_text"]] == 1))
        tab = np.mean(X[:, F["num_line_frac"]] > 0.25); lv = 2 if (scan > thr or chart > thr) else 1 if tab > thr else 0
        for i in ix: out[i] = lv
    return out


def main():
    t0 = time.time(); cal = load("cal"); te = load("test"); n = len(te["units"])
    print(f"cal pages {len(cal['units'])} q {cal['nq']} | test pages {n} q {te['nq']} | load {time.time() - t0:.0f}s", flush=True)
    rt = LearnedRouter().fit(cal["X"], cal["G"], cal["S"]); Gp, Cp = rt.predict(te["X"])
    # ---- router diagnostics (test)
    diag = {}
    for l, nm in ((1, "medium"), (2, "heavy")):
        y = (te["G"][:, l] > 0).astype(int)
        diag[f"auc_gain_{nm}"] = roc_auc_score(y, Gp[:, l]) if 0 < y.sum() < len(y) else float("nan")
        diag[f"spearman_cost_{nm}"] = spearmanr(Cp[:, l], te["S"][:, l])[0]
    imp = dict(zip(P.FEATS, np.round((rt.gm.feature_importances_ + rt.gh.feature_importances_) / 2, 3))); print("diag", diag, "\nfeature importance", imp, flush=True)
    base_extra = te["S"][:, 2].sum() - te["S"][:, 0].sum(); rows, kinds = [], {}

    def add(name, bf, lv, prof=True, extra=None):
        m, pk = evaluate(te, lv, prof); m.update(config=name, budget_frac=bf, **(extra or {})); rows.append(m); kinds[(name, bf)] = pk
        print(f"{name:22s} B={bf!s:5s} recall={m['hybrid_recall']:.3f} sec={m['total_sec']:7.1f} heavy={m['frac_heavy']:.2f} med={m['frac_medium']:.2f}", flush=True)

    for nm, l in (("uniform_fast", 0), ("uniform_medium", 1), ("uniform_heavy", 2)): add(nm, None, [l] * n, prof=False)
    add("doc_heuristic", None, heuristic_doc_levels(te))
    for bf in (0.03, 0.06, 0.1, 0.15, 0.2, 0.3, 0.45, 0.7):
        B = bf * base_extra
        lv = plan(Gp, Cp, B); add("page_learned", bf, lv)
        spent = sum(te["S"][i, l] - te["S"][i, 0] for i, l in enumerate(lv))
        add("page_oracle", bf, plan(te["G"].astype(float), te["S"], spent), prof=False)         # same true path-spend, true gains/costs
        add("doc_learned", bf, doc_levels(te, Gp, Cp, B))
        if bf in (0.06, 0.15, 0.3):
            rs = [evaluate(te, plan_random(Cp, B, np.random.default_rng(s)), True) for s in range(3)]
            m = {k: float(np.mean([r[0][k] for r in rs])) for k in rs[0][0]}; m.update(config="page_random", budget_frac=bf); rows.append(m)
            print(f"{'page_random(3 seeds)':22s} B={bf!s:5s} recall={m['hybrid_recall']:.3f} sec={m['total_sec']:7.1f}", flush=True)
    df = pd.DataFrame(rows); df.to_csv("results.csv", index=False)
    pd.DataFrame([dict(config=k[0], budget_frac=k[1], **v) for k, v in kinds.items()]).to_csv("per_kind.csv", index=False)
    json.dump(dict(diag=diag, importance=imp, base_extra_sec=base_extra, n_pages=n, n_q=te["nq"],
                   page_mix=dict(collections.Counter(u["kind"] for u in te["units"]))), open("meta.json", "w"), indent=1, default=float)
    # per-kind truth table: local evidence by path (what the router is trying to exploit)
    tk = collections.defaultdict(lambda: np.zeros(8))
    for i, u in enumerate(te["units"]): tk[u["kind"]] += np.r_[te["L"][i], len(u["qids"]), te["S"][i], 1]
    pd.DataFrame({k: dict(pages=v[7], questions=v[3], fast_hits=v[0], medium_hits=v[1], heavy_hits=v[2], fast_sec=v[4], medium_sec=v[5], heavy_sec=v[6]) for k, v in tk.items()}).T.to_csv("kind_truth.csv")
    print("done", round(time.time() - t0), "s")


if __name__ == "__main__": main()