"""Did a change really improve accuracy?  Compare two real_eval runs on the SAME questions.

  python scripts/compare_runs.py results/real/real results/real/real_guard
  python scripts/compare_runs.py results/real2/base results/real2/final --out compare_real2.csv

For every setup column both runs have (found_fast_everywhere, found_heavy_everywhere, found_routed@0.3, ...) it prints
recall A, recall B, the change (B - A) and a 95% confidence interval from a PAIRED bootstrap that resamples whole DOCUMENTS
(questions from one document are not independent). If the interval contains 0, the change could be luck.
It also prints time and regret for the main setups from summary.csv, so you can see accuracy AND cost.
Folder names are just labels: real_eval.py writes to results/real/<tag>/; copy or rename a run to keep it as a baseline."""
import sys, pathlib, argparse
import numpy as np, pandas as pd


def paired_ci(diff, docs, n=3000, seed=0):
    d = pd.DataFrame(dict(d=diff, doc=docs)).groupby("doc").d.agg(["sum", "count"]); s, c = d["sum"].to_numpy(float), d["count"].to_numpy(float)
    rng = np.random.default_rng(seed); idx = rng.integers(0, len(d), (n, len(d)))
    boot = s[idx].sum(1) / c[idx].sum(1); return float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))


def compare(a_dir, b_dir):
    qa = pd.read_csv(pathlib.Path(a_dir) / "questions.csv"); qb = pd.read_csv(pathlib.Path(b_dir) / "questions.csv")
    if not (len(qa) == len(qb) and (qa.qid.values == qb.qid.values).all() and (qa.question.values == qb.question.values).all()):
        raise SystemExit("the two runs do not have the same questions; compare runs of the same split only")
    rows = []
    for c in [c for c in qa.columns if c.startswith("found_") and c in qb.columns]:
        diff = qb[c].to_numpy(float) - qa[c].to_numpy(float); lo, hi = paired_ci(diff, qa.doc.values)
        rows.append(dict(setup=c[6:], recall_A=qa[c].mean(), recall_B=qb[c].mean(), change=diff.mean(), ci_low=lo, ci_high=hi,
                         questions_gained=int((diff > 0).sum()), questions_lost=int((diff < 0).sum()), significant="YES" if lo > 0 or hi < 0 else "no"))
    return pd.DataFrame(rows), len(qa), qa.doc.nunique()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("a"); ap.add_argument("b"); ap.add_argument("--out"); x = ap.parse_args()
    t, nq, nd = compare(x.a, x.b); pd.set_option("display.width", 200)
    print(f"A = {x.a}\nB = {x.b}\n{nq} questions from {nd} documents. change = B minus A, 95% CI from a paired bootstrap over documents.\n")
    print(t.round(3).to_string(index=False))
    sa, sb = pd.read_csv(pathlib.Path(x.a) / "summary.csv"), pd.read_csv(pathlib.Path(x.b) / "summary.csv")
    keys = [("fast_everywhere", "-", None), ("heavy_everywhere", "-", None), ("doc_rule", "-", None), ("page_routed", "real", 0.15), ("page_routed", "real", 0.3),
            ("page_routed", "real", 0.5), ("doc_routed", "real", 0.3), ("oracle", "real", 0.3), ("random_pages", "-", 0.3)]
    pick = lambda df, s, r, b: (lambda m: m.iloc[0] if len(m) else None)(df[(df.setup == s) & (df.router == r) & (df.budget.isna() if b is None else np.isclose(df.budget.fillna(-1), b))])
    out = []
    for s, r, b in keys:
        ra, rb = pick(sa, s, r, b), pick(sb, s, r, b)
        if ra is None or rb is None: continue
        out.append(dict(setup=f"{s}{'' if b is None else '@' + str(b)}", recall_A=ra.recall, recall_B=rb.recall, sec_A=ra.sec, sec_B=rb.sec,
                        regret_A=ra.get("regret_vs_oracle", np.nan), regret_B=rb.get("regret_vs_oracle", np.nan)))
    print("\nrecall, time (s) and regret vs oracle:\n" + pd.DataFrame(out).round(3).to_string(index=False))
    if x.out: t.to_csv(x.out, index=False)


if __name__ == "__main__": main()
