"""Multi-seed evaluation with document-clustered bootstrap CIs, plus a cascade (fast -> check -> escalate) baseline.
Router is trained ONCE on `data/cal`; every test split (different seed and different documents) is only used for measuring."""
import sys, collections, numpy as np, pandas as pd
import pipeline as P, run_bench as R
from router import LearnedRouter, plan, plan_random

SPLITS = [s for s in ("test", "test3", "test4", "test5") if __import__("pathlib").Path(f"data/{s}/cache.pkl").exists() or __import__("pathlib").Path(f"data/{s}/manifest.json").exists()]
BUDGETS = (0.15, 0.3, 0.45, 0.7); F = {k: i for i, k in enumerate(P.FEATS)}


def hits_for(d, levels, extra_sec=0.0, with_prof=True):
    chunks, tables = [], []
    for r, l in zip(d["res"], levels): c = r["res"][R.PN[l]]; chunks += c["chunks"]; tables += c["tables"]
    idx = P.Index(chunks, tables, dense=False); h = {}
    for q in d["qa"].values():
        h[q["id"]] = int(any(P.ev(c, q) for c in idx.search(q["q"], 5)) or idx.sql.lookup(q["q"]) == q["gold"])
    sec = sum(d["S"][i, l] for i, l in enumerate(levels)) + (d["prof"].sum() if with_prof else 0) + extra_sec
    return h, sec


def cascade_levels(d, t_tab, tab_to, charts=True):
    """cheap check on the fast result's signals; escalate only when it looks lossy. Pays fast cost AND the escalated cost."""
    X = d["X"]; lv = np.zeros(len(X), int)
    noText = (X[:, F["has_text"]] == 0) & (X[:, F["fmt_csv"]] == 0)
    chart = (X[:, F["n_imgs"]] > 0) & (X[:, F["img_area"]] > 0.1) if charts else np.zeros(len(X), bool)
    tab = (X[:, F["num_line_frac"]] > t_tab) | (X[:, F["fmt_csv"]] == 1)
    lv[tab] = tab_to; lv[noText | chart] = 2
    return lv.tolist()


def main():
    cal = R.load("cal"); rt = LearnedRouter().fit(cal["X"], cal["G"], cal["S"]); rows = []; hitrec = {}
    for sp in SPLITS:
        d = R.load(sp); n = len(d["units"]); Gp, Cp = rt.predict(d["X"]); base = d["S"][:, 2].sum() - d["S"][:, 0].sum()
        docs = {q["id"]: f"{sp}:{u['doc']}" for u in d["units"] for q in [d["qa"][i] for i in u["qids"]]}
        cfgs = [("uniform_fast", None, [0] * n, 0.0, False), ("uniform_heavy", None, [2] * n, 0.0, False)]
        for t in (0.1, 0.25, 0.4):
            for to in (1, 2):
                lv = cascade_levels(d, t, to); ex = float(d["S"][:, 0].sum()); cfgs.append((f"cascade_t{t}_{'med' if to == 1 else 'heavy'}", None, lv, ex, True))
        for bf in BUDGETS:
            B = bf * base; lv = plan(Gp, Cp, B); cfgs.append(("page_learned", bf, lv, 0.0, True))
            spent = sum(d["S"][i, l] - d["S"][i, 0] for i, l in enumerate(lv)); cfgs.append(("page_oracle", bf, plan(d["G"].astype(float), d["S"], spent), 0.0, False))
            cfgs.append(("doc_learned", bf, R.doc_levels(d, Gp, Cp, B), 0.0, True)); cfgs.append(("page_random", bf, plan_random(Cp, B, np.random.default_rng(7)), 0.0, True))
        for name, bf, lv, ex, prof in cfgs:
            h, sec = hits_for(d, lv, ex, prof); hitrec[(sp, name, bf)] = (h, docs); rows.append(dict(split=sp, config=name, budget_frac=bf, recall=np.mean(list(h.values())), sec=sec, n_q=len(h)))
            print(sp, name, bf, round(rows[-1]["recall"], 3), round(sec, 1), flush=True)
    df = pd.DataFrame(rows); df.to_csv("multiseed.csv", index=False)
    # ---- summary across seeds
    s = df.groupby(["config", "budget_frac"], dropna=False).agg(recall_mean=("recall", "mean"), recall_std=("recall", "std"), sec_mean=("sec", "mean")).reset_index(); s.to_csv("multiseed_summary.csv", index=False)
    print(s.round(3).to_string(index=False))
    # ---- paired, document-clustered bootstrap of (page_learned - other) at equal budget
    rng = np.random.default_rng(0); out = []
    for bf in BUDGETS:
        for other in ("doc_learned", "page_random", "page_oracle"):
            per = collections.defaultdict(lambda: [0.0, 0])
            for sp in SPLITS:
                a, docs = hitrec[(sp, "page_learned", bf)]; b, _ = hitrec[(sp, other, bf)]
                for qid in a: per[docs[qid]][0] += a[qid] - b[qid]; per[docs[qid]][1] += 1
            arr = np.array(list(per.values())); diffs = []
            for _ in range(2000):
                ix = rng.integers(0, len(arr), len(arr)); diffs.append(arr[ix, 0].sum() / arr[ix, 1].sum())
            out.append(dict(budget_frac=bf, vs=other, mean_diff=arr[:, 0].sum() / arr[:, 1].sum(), ci_lo=np.percentile(diffs, 2.5), ci_hi=np.percentile(diffs, 97.5), n_docs=len(arr)))
    ci = pd.DataFrame(out); ci.to_csv("bootstrap_ci.csv", index=False); print(ci.round(4).to_string(index=False))


if __name__ == "__main__": main()