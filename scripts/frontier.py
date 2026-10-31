"""Is the learned router on/above the cascade at EQUAL cost? Extends the budget sweep to 0.8-1.0 and interpolates the learned
curve at the cascade's mean cost (4 splits, same protocol as multiseed.py)."""
import numpy as np, pandas as pd
import pipeline as P, run_bench as R, multiseed as M
from router import LearnedRouter, plan

EXTRA = (0.8, 0.9, 1.0)


def main():
    cal = R.load("cal"); rt = LearnedRouter().fit(cal["X"], cal["G"], cal["S"]); rows = []
    for sp in M.SPLITS:
        d = R.load(sp); Gp, Cp = rt.predict(d["X"]); base = d["S"][:, 2].sum() - d["S"][:, 0].sum()
        for bf in EXTRA:
            for name, lv in (("page_learned", plan(Gp, Cp, bf * base)), ("doc_learned", R.doc_levels(d, Gp, Cp, bf * base))):
                h, sec = M.hits_for(d, lv); rows.append(dict(split=sp, config=name, budget_frac=bf, recall=np.mean(list(h.values())), sec=sec)); print(rows[-1], flush=True)
    new = pd.DataFrame(rows); old = pd.read_csv("multiseed.csv"); allr = pd.concat([old[old.config.isin(["page_learned", "doc_learned"])], new]); allr.to_csv("frontier.csv", index=False)
    s = allr.groupby(["config", "budget_frac"]).agg(recall=("recall", "mean"), sec=("sec", "mean")).reset_index()
    casc = old[old.config == "cascade_t0.25_heavy"].agg({"recall": "mean", "sec": "mean"}); heavy = old[old.config == "uniform_heavy"].agg({"recall": "mean", "sec": "mean"})
    print("\ncascade", casc.round(4).to_dict(), "| heavy-everywhere", heavy.round(4).to_dict())
    for cfg in ("page_learned", "doc_learned"):
        c = s[s.config == cfg].sort_values("sec"); pts = list(zip(c.sec, c.recall)) + [(heavy.sec, heavy.recall)]
        r_at = np.interp(casc.sec, [p[0] for p in pts], [p[1] for p in pts]); print(f"{cfg}: interpolated recall at cascade cost ({casc.sec:.0f}s) = {r_at:.4f}  (cascade {casc.recall:.4f})")
        full = c[c.budget_frac >= 0.9]; print(full.round(4).to_string(index=False))


if __name__ == "__main__": main()
