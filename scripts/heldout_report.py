"""Step 7: held-out before/after for every declared ablation, per split (real2, real3) and pooled (documents of both).
Reads results/real/<tag>/ (default path = before) and results/real/<tag>_<ablation>/ (after); writes results/real/heldout_ablations.csv and .md.
Metrics: recall (paired bootstrap over documents, 95% CI), time (s), regret vs oracle. Nothing here is used for tuning."""
import pathlib, sys
import numpy as np, pandas as pd
from compare_runs import paired_ci

R = pathlib.Path("results/real")
ABL = {"guard": "guard", "textlabels": "textlabels", "headprefix+doctitle": "headprefix+doctitle", "caption": "caption", "ocrpsm3": "ocrpsm3", "llmsql": "llmsql", "fe-minilm": "fe-minilm"}
SETUPS = [("fast_everywhere", "-", None), ("heavy_everywhere", "-", None), ("page_routed", "real", 0.15), ("page_routed", "real", 0.3), ("page_routed", "real", 0.5)]
COL = {"fast_everywhere": "found_fast_everywhere", "heavy_everywhere": "found_heavy_everywhere", 0.15: "found_routed@0.15", 0.3: "found_routed@0.3", 0.5: "found_routed@0.5"}


def row(df, s, r, b):
    m = df[(df.setup == s) & (df.router == r) & (df.budget.isna() if b is None else np.isclose(df.budget.fillna(-1), b))]
    return m.iloc[0] if len(m) else None


def main():
    out = []
    for abl, suf in ABL.items():
        QA, QB, doc = [], [], []; per = {}
        for tag in ("real2", "real3"):
            a, b = R / tag, R / f"{tag}_{suf}"
            if not (b / "questions.csv").exists(): continue
            qa, qb = pd.read_csv(a / "questions.csv"), pd.read_csv(b / "questions.csv")
            assert (qa.qid.values == qb.qid.values).all(); per[tag] = (qa, qb, pd.read_csv(a / "summary.csv"), pd.read_csv(b / "summary.csv"))
        views = dict(per); 
        if len(per) == 2: views["pooled"] = None
        for tag, v in views.items():
            for s, r, bgt in SETUPS:
                key = COL[s] if bgt is None else COL[bgt]
                if tag == "pooled":
                    qa = pd.concat([per[t][0].assign(doc=t + "/" + per[t][0].doc) for t in per]); qb = pd.concat([per[t][1] for t in per]); sa = sb = None
                    A, B = qa[key].to_numpy(float), qb[key].to_numpy(float); docs = qa.doc.values
                    ra = [row(per[t][2], s, r, bgt) for t in per]; rb = [row(per[t][3], s, r, bgt) for t in per]
                    sec_a, sec_b = sum(x.sec for x in ra), sum(x.sec for x in rb)
                    reg_a = np.nanmean([x.get("regret_vs_oracle", np.nan) for x in ra]); reg_b = np.nanmean([x.get("regret_vs_oracle", np.nan) for x in rb])
                else:
                    qa, qb, sa, sb = v; A, B = qa[key].to_numpy(float), qb[key].to_numpy(float); docs = qa.doc.values
                    ra, rb = row(sa, s, r, bgt), row(sb, s, r, bgt); sec_a, sec_b = ra.sec, rb.sec
                    reg_a, reg_b = ra.get("regret_vs_oracle", np.nan), rb.get("regret_vs_oracle", np.nan)
                lo, hi = paired_ci(B - A, docs)
                out.append(dict(ablation=abl, split=tag, setup=s + ("" if bgt is None else f"@{bgt}"), questions=len(A), recall_before=A.mean(), recall_after=B.mean(), change=(B - A).mean(),
                                ci_low=lo, ci_high=hi, significant="YES" if lo > 0 or hi < 0 else "no", sec_before=sec_a, sec_after=sec_b, regret_before=reg_a, regret_after=reg_b))
    df = pd.DataFrame(out); df.to_csv(R / "heldout_ablations.csv", index=False)
    md = ["| ablation | split | setup | recall before | after | change | 95% CI | sig | time before -> after (s) | regret before -> after |", "|---|---|---|---|---|---|---|---|---|---|"]
    for r in df.itertuples():
        md.append(f"| {r.ablation} | {r.split} | {r.setup} | {r.recall_before:.3f} | {r.recall_after:.3f} | {r.change:+.3f} | [{r.ci_low:+.3f}, {r.ci_high:+.3f}] | {r.significant} | {r.sec_before:.1f} -> {r.sec_after:.1f} | {r.regret_before:.3f} -> {r.regret_after:.3f} |")
    (R / "heldout_ablations.md").write_text("\n".join(md)); print("\n".join(md))


if __name__ == "__main__": main()
