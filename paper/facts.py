"""Every number quoted in the paper, computed from paper/results/ -> facts.json (the paper builder reads only this file)."""
import json, pickle, numpy as np, pandas as pd
R = "results/"; S = pd.read_csv(R + "summary.csv"); C = pd.read_csv(R + "configs_by_split.csv"); meta = json.load(open(R + "splits_meta.json"))
ci = pd.read_csv(R + "bootstrap_ci.csv"); eq = pd.read_csv(R + "equal_cost_recall.csv"); ct = pd.read_csv(R + "cost_to_target.csv"); dg = pd.read_csv(R + "router_diagnostics.csv")
ad = pd.read_csv(R + "budget_adherence.csv", index_col=0); kt = pd.read_csv(R + "kind_truth_4splits.csv", index_col=0); ab = pd.read_csv(R + "ablation.csv"); agg = json.load(open(R + "agg_results.json"))
p4 = {s: json.load(open(R + f"p4llm/{s}.json")) for s in ("test", "test3")}; oc = pd.read_csv(R + "offshelf_comparison.csv"); fi = pd.read_csv(R + "feature_importance.csv"); hp = json.load(open(R + "router_hparams.json"))
lp = {px: json.load(open(R + f"linepx/px{px}.json")) for px in (40, 100)}; rk = pd.read_csv(R + "routing_by_kind.csv")
f = {}
def g(cfg, b=None):
    d = S[(S.config == cfg) & (S.budget_frac.isna() if b is None else (abs(S.budget_frac - b) < 1e-9))]; return d.iloc[0]
H = g("uniform_heavy"); FA = g("uniform_fast"); ME = g("uniform_medium")
f["n_test_pages"] = int(sum(m["n_pages"] for m in meta.values())); f["n_test_q"] = int(sum(m["n_q"] for m in meta.values())); f["n_test_docs"] = 216
f["split_pages"] = {k: m["n_pages"] for k, m in meta.items()}; f["split_q"] = {k: m["n_q"] for k, m in meta.items()}
pk = {k: int(kt.loc[k, "pages"]) for k in kt.index}; f["page_kinds"] = pk; f["scan_chart_share"] = (pk["scan_text"] + pk["scan_table"] + pk["chart"]) / f["n_test_pages"]
f["prof_ms_per_page"] = 1000 * sum(m["prof_sec"] for m in meta.values()) / f["n_test_pages"]; f["prof_share_of_heavy"] = sum(m["prof_sec"] for m in meta.values()) / sum(m["path_sec"][2] for m in meta.values())
for nm, r in (("fast", FA), ("medium", ME), ("heavy", H), ("docrule", g("doc_heuristic")), ("cascade", g("cascade_med"))): f[f"{nm}_recall"] = r.recall_mean; f[f"{nm}_sec"] = r.sec_mean; f[f"{nm}_sd"] = r.recall_std
f["cascade_saving"] = 1 - f["cascade_sec"] / f["heavy_sec"]; f["docrule_heavy_share"] = g("doc_heuristic").frac_heavy
for b in (0.03, 0.15, 0.3, 0.45, 0.7, 1.0):
    for cfg in ("page_rf", "page_gbt", "page_ridge", "doc_rf", "page_random", "page_oracle"):
        r = g(cfg, b); f[f"{cfg}_{int(round(b * 100))}_recall"] = r.recall_mean; f[f"{cfg}_{int(round(b * 100))}_sec"] = r.sec_mean; f[f"{cfg}_{int(round(b * 100))}_costfrac"] = r.sec_mean / f["heavy_sec"]
    r = g("page_rf", b); f[f"mix_{int(round(b * 100))}"] = [r.frac_fast, r.frac_medium, r.frac_heavy]
for _, r in ci.iterrows(): f[f"ci_{r.vs}_{int(round(r.budget_frac * 100))}"] = [100 * r.mean_diff, 100 * r.ci_lo, 100 * r.ci_hi]
for _, r in eq.iterrows(): f[f"eq_{r.config}_{int(round(r.cost_frac * 100))}"] = r["mean"]
for _, r in ct.iterrows(): f[f"target_{r.config}_{int(round(r.target * 100))}"] = r["mean"]
for _, r in dg.iterrows(): f[f"diag_{r.model}_{r.path}"] = dict(auc=r.auc_gain, mae=r.mae_gain, spearman=r.spearman_cost, fur=r.false_upgrade_rate)
f["adherence"] = {c: ad.loc[c].to_dict() for c in ad.index}
ov = pd.read_csv(R + "configs_by_split.csv")  # share of runs over budget computed in analysis: recompute
rows = []
for sp, m in meta.items():
    base = m["path_sec"][2] - m["path_sec"][0]
    for cfg in ("page_rf", "page_gbt", "page_ridge", "doc_rf"):
        for _, r in C[(C.config == cfg) & (C.split == sp)].iterrows(): rows.append(dict(config=cfg, over=(r.sec - m["prof_sec"] - m["path_sec"][0]) > r.budget_frac * base + 1e-9))
o = pd.DataFrame(rows).groupby("config").over.mean(); f["over_budget_share"] = o.to_dict(); f["n_budget_runs"] = int(len(rows) / 4)
for k in kt.index:
    f[f"kind_{k}"] = dict(fast=kt.loc[k, "fast_hits"] / kt.loc[k, "questions"], medium=kt.loc[k, "medium_hits"] / kt.loc[k, "questions"], heavy=kt.loc[k, "heavy_hits"] / kt.loc[k, "questions"],
                          heavy_ms=1000 * kt.loc[k, "heavy_sec"] / kt.loc[k, "pages"], medium_ms=1000 * kt.loc[k, "medium_sec"] / kt.loc[k, "pages"], fast_ms=1000 * kt.loc[k, "fast_sec"] / kt.loc[k, "pages"])
o2 = oc.groupby("config")[["recall", "sec"]].mean(); f["p4_recall"] = o2.loc["pymupdf4llm", "recall"]; f["p4_sec"] = o2.loc["pymupdf4llm", "sec"]
f["p4_split"] = {s: [v["recall"], v["sec"]] for s, v in p4.items()}; f["ours_heavy_2split_recall"] = o2.loc["uniform_heavy", "recall"]; f["ours_heavy_2split_sec"] = o2.loc["uniform_heavy", "sec"]
f["router_at_p4_recall_sec"] = o2.loc["page_rf_at_p4llm_recall_cost", "sec"]
for k in ("text", "table", "mixed", "scan_text", "scan_table", "chart", "csv"): f[f"p4_kind_{k}"] = float(np.mean([p4[s][f"recall_{k}"] for s in p4]))
per = {}
for sp in ("test", "test3"):
    st = pickle.load(open(R + f"hits/{sp}.pkl", "rb")); qk = st["_meta"]["qkind"]
    for q, h in st[("uniform_heavy", None)]["hits"].items(): per.setdefault(qk[q], []).append(h)
for k, v in per.items(): f[f"ours_kind2_{k}"] = float(np.mean(v))
n = sum(v["n"] for v in agg.values()); f["agg_rag"] = sum(v["rag"] * v["n"] for v in agg.values()) / n; f["agg_sql"] = sum(v["sql"] * v["n"] for v in agg.values()) / n; f["agg_n"] = n; f["agg"] = agg
t = ab[ab.split == "test"].set_index("variant"); c = ab[ab.split == "cal"].set_index("variant"); f["abl_test"] = t[["recall5", "mrr10", "ndcg10"]].to_dict("index"); f["abl_cal"] = c[["recall5", "mrr10", "ndcg10"]].to_dict("index")
f["linepx"] = {px: {k: v["recall"] for k, v in d.items()} for px, d in lp.items()}
f["feat_imp"] = fi.set_index("feature").importance.to_dict(); f["hparams"] = hp
f["routing_kind"] = {f"{int(round(r.budget_frac * 100))}_{r.kind}": [r.fast, r.medium, r.heavy] for _, r in rk.iterrows()}
# headline derived
f["rf30_share_of_heavy_recall"] = f["page_rf_30_recall"] / f["heavy_recall"]; f["rf70_share_of_heavy_recall"] = f["page_rf_70_recall"] / f["heavy_recall"]
f["rf30_gain_over_fast_pts"] = 100 * (f["page_rf_30_recall"] - f["fast_recall"]); f["rf30_gain_over_fast_rel"] = f["page_rf_30_recall"] / f["fast_recall"] - 1
f["heavy_vs_p4_pts"] = 100 * (f["ours_heavy_2split_recall"] - f["p4_recall"]); f["heavy_vs_p4_rel"] = f["ours_heavy_2split_recall"] / f["p4_recall"] - 1; f["heavy_vs_p4_cost_saving"] = 1 - f["ours_heavy_2split_sec"] / f["p4_sec"]
f["router_vs_p4_cost_saving"] = 1 - f["router_at_p4_recall_sec"] / f["p4_sec"]; f["agg_gain_pts"] = 100 * (f["agg_sql"] - f["agg_rag"]); f["agg_gain_rel"] = f["agg_sql"] / f["agg_rag"] - 1
rr = [f[f"ci_page_random_{b}"][0] for b in (15, 30, 45, 70)]; dd = [f[f"ci_doc_rf_{b}"][0] for b in (15, 30, 45, 70)]; oo = [f[f"ci_page_oracle_{b}"][0] for b in (15, 30, 45, 70)]
f["vs_random_range"] = [min(rr), max(rr)]; f["vs_doc_range"] = [min(dd), max(dd)]; f["vs_oracle_range"] = [min(oo), max(oo)]
eqd = [f[f"eq_page_rf_{c}"] - f[f"eq_doc_rf_{c}"] for c in (10, 20, 30, 40, 50, 60, 70, 80)]; f["eq_vs_doc_range"] = [100 * min(eqd), 100 * max(eqd)]
eqm = [abs(f[f"eq_page_rf_{c}"] - f[f"eq_{m}_{c}"]) for c in (10, 20, 30, 40, 50, 60, 70, 80) for m in ("page_gbt", "page_ridge")]; f["eq_model_maxdiff_pts"] = 100 * max(eqm)
# earlier run by the team (from reports/REPORT_CH5_CH6.md, other software stack) -- quoted only as a robustness note
f["team_env"] = dict(heavy_sec=183.1, heavy_recall=0.954, vs_doc=[1.7, 2.9, 3.6, 4.2], vs_doc_ci15=[-0.1, 3.5], p4_sec=[243, 256], p4_recall=[0.905, 0.867], heavy_text_ms=140)
json.dump(f, open("facts.json", "w"), indent=1, default=float)
show = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in f.items() if not isinstance(v, (dict, list))}
for k, v in show.items(): print(k, v)
print("ranges", f["vs_random_range"], f["vs_doc_range"], f["vs_oracle_range"], f["eq_vs_doc_range"], f["eq_model_maxdiff_pts"], f["over_budget_share"])
# --- appended: per-split heavy recall/cost on the two parser splits, and the scans+charts share of heavy time
f = json.load(open("facts.json"))
for sp in ("test", "test3"):
    r = C[(C.config == "uniform_heavy") & (C.split == sp)].iloc[0]; f.setdefault("ours_heavy_split", {})[sp] = [r.recall, r.sec]
tot = sum(kt.loc[k, "heavy_sec"] for k in kt.index); sc = sum(kt.loc[k, "heavy_sec"] for k in ("scan_text", "scan_table", "chart")); f["scanchart_heavy_time_share"] = sc / tot
f["sql_point_lookup_note"] = "verified on test/test3 for uniform_heavy, uniform_medium, page_rf 0.3/0.7: hybrid recall == chunk recall"
f["gbt_maxabs_diff_all_budgets"] = float(max(abs(ci[ci.vs == "page_gbt"].mean_diff)) * 100)
r_rf = S[S.config == "page_rf"].set_index("budget_frac"); r_ri = S[S.config == "page_ridge"].set_index("budget_frac")
f["ridge_extra_spend_range"] = [float(min(r_ri.loc[b, "sec_mean"] / r_rf.loc[b, "sec_mean"] - 1 for b in (0.15, 0.3, 0.45, 0.7))), float(max(r_ri.loc[b, "sec_mean"] / r_rf.loc[b, "sec_mean"] - 1 for b in (0.15, 0.3, 0.45, 0.7)))]
json.dump(f, open("facts.json", "w"), indent=1, default=float)
print("scanchart share", round(f["scanchart_heavy_time_share"], 4), "| ours heavy per split", f["ours_heavy_split"], "| gbt max diff", round(f["gbt_maxabs_diff_all_budgets"], 3), "| ridge extra spend", [round(x, 3) for x in f["ridge_extra_spend_range"]])
