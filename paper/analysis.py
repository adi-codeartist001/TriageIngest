"""Derived tables for the paper from paper/results/*: equal-cost comparison, budget adherence, cost to reach a recall target,
headline numbers, routing decisions by page kind (re-plans with the saved routers; no re-extraction).
usage: PYTHONPATH=src:scripts:paper python paper/analysis.py"""
import json, pickle, collections, pathlib
import numpy as np, pandas as pd
import run_bench as R
from router import plan
import experiments as E

OUT = E.OUT; SPL = E.SPLITS
df = pd.read_csv(OUT / "configs_by_split.csv"); meta = json.load(open(OUT / "splits_meta.json"))
heavy = df[df.config == "uniform_heavy"].set_index("split"); fast = df[df.config == "uniform_fast"].set_index("split")
df["cost_frac"] = df.sec / df.split.map(heavy.sec)

# ---- 1. recall at EQUAL ACTUAL COST (fraction of that split's heavy-everywhere cost), linear interpolation per split
grid = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8]); rows = []
for cfg in ("page_rf", "page_gbt", "page_ridge", "doc_rf", "page_random", "page_oracle"):
    for sp in SPL:
        d = df[(df.config == cfg) & (df.split == sp)].sort_values("cost_frac")
        x = np.r_[fast.loc[sp, "sec"] / heavy.loc[sp, "sec"], d.cost_frac.values]; y = np.r_[fast.loc[sp, "recall"], d.recall.values]
        for g in grid: rows.append(dict(config=cfg, split=sp, cost_frac=g, recall=np.interp(g, x, y) if g <= x.max() else np.nan))
eq = pd.DataFrame(rows); eqs = eq.groupby(["config", "cost_frac"]).recall.agg(["mean", "std"]).reset_index(); eqs.to_csv(OUT / "equal_cost_recall.csv", index=False)
print("=== recall at equal actual cost (fraction of heavy-everywhere cost), mean of 4 splits ===")
print(eqs.pivot(index="cost_frac", columns="config", values="mean").round(3).to_string())

# ---- 2. budget adherence: realized extra seconds / intended budget B
rows = []
for sp in SPL:
    base = meta[sp]["path_sec"][2] - meta[sp]["path_sec"][0]
    for cfg in ("page_rf", "page_gbt", "page_ridge", "doc_rf"):
        for _, r in df[(df.config == cfg) & (df.split == sp)].iterrows():
            extra = r.sec - meta[sp]["prof_sec"] - meta[sp]["path_sec"][0]; rows.append(dict(config=cfg, split=sp, budget_frac=r.budget_frac, ratio=extra / (r.budget_frac * base)))
ad = pd.DataFrame(rows); ads = ad[ad.budget_frac.isin(E.MAIN_BUDGETS)].groupby(["config", "budget_frac"]).ratio.mean().unstack(); ads.to_csv(OUT / "budget_adherence.csv")
print("\n=== realized extra cost / budget (1.00 = exactly on budget) ==="); print(ads.round(3).to_string())
over = ad.groupby("config").apply(lambda g: float(np.mean(g.ratio > 1.0))).rename("share_over_budget"); print(over.round(3).to_string())

# ---- 3. cost (fraction of heavy) needed to reach a recall target, per split then mean
rows = []
for cfg in ("page_rf", "doc_rf", "page_random", "page_oracle", "page_gbt", "page_ridge"):
    for sp in SPL:
        d = df[(df.config == cfg) & (df.split == sp)].sort_values("cost_frac"); x = np.r_[fast.loc[sp, "sec"] / heavy.loc[sp, "sec"], d.cost_frac.values]; y = np.r_[fast.loc[sp, "recall"], np.maximum.accumulate(d.recall.values)]
        for t in (0.75, 0.80, 0.85, 0.90): rows.append(dict(config=cfg, split=sp, target=t, cost_frac=np.interp(t, y, x) if y.max() >= t else np.nan))
ct = pd.DataFrame(rows).groupby(["config", "target"]).cost_frac.agg(["mean", "count"]).reset_index(); ct.to_csv(OUT / "cost_to_target.csv", index=False)
print("\n=== cost needed to reach recall target (fraction of heavy cost; count = splits that reach it) ==="); print(ct.pivot(index="target", columns="config", values="mean").round(3).to_string())

# ---- 4. routing decisions by page kind (page_rf), pooled over the 4 splits
rts = pickle.load(open(OUT / "routers.pkl", "rb")); mix = collections.defaultdict(lambda: np.zeros(3)); kinds_n = collections.Counter()
for sp in SPL:
    d = R.load(sp); Gp, Cp = rts["rf"].predict(d["X"]); base = d["S"][:, 2].sum() - d["S"][:, 0].sum()
    for bf in (0.15, 0.3, 0.7):
        lv = plan(Gp, Cp, bf * base)
        for u, l in zip(d["units"], lv): mix[(bf, u["kind"])][l] += 1
rm = pd.DataFrame([dict(budget_frac=b, kind=k, fast=v[0] / v.sum(), medium=v[1] / v.sum(), heavy=v[2] / v.sum(), pages=int(v.sum())) for (b, k), v in mix.items()]).sort_values(["budget_frac", "kind"])
rm.to_csv(OUT / "routing_by_kind.csv", index=False); print("\n=== page_rf routing by kind ==="); print(rm.round(3).to_string(index=False))

# ---- 5. off-the-shelf parser vs ours on the same splits
p4 = {sp: json.load(open(OUT / "p4llm" / f"{sp}.json")) for sp in ("test", "test3")}; rows = []
for sp, v in p4.items():
    for cfg in ("uniform_heavy", "cascade_med"):
        r = df[(df.config == cfg) & (df.split == sp)].iloc[0]; rows.append(dict(split=sp, config=cfg, recall=r.recall, sec=r.sec))
    rows.append(dict(split=sp, config="pymupdf4llm", recall=v["recall"], sec=v["sec"]))
    lr = df[(df.config == "page_rf") & (df.split == sp)].sort_values("sec"); rows.append(dict(split=sp, config="page_rf_at_p4llm_recall_cost", recall=v["recall"], sec=float(np.interp(v["recall"], np.maximum.accumulate(lr.recall.values), lr.sec.values))))
pc = pd.DataFrame(rows); pc.to_csv(OUT / "offshelf_comparison.csv", index=False); print("\n=== off-the-shelf comparison (test, test3) ==="); print(pc.groupby("config")[["recall", "sec"]].mean().round(3).to_string())
kinds = ["text", "table", "mixed", "scan_text", "scan_table", "chart", "csv"]
print({k: round(float(np.mean([p4[s][f'recall_{k}'] for s in p4])), 3) for k in kinds})
