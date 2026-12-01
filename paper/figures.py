"""Result figures for the paper, all read from paper/results/ (fresh 4-split run)."""
import json, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = "results/"; F = "figures/"
NAVY, INK, MUTED, GRID = "#1b2a4a", "#1f1f1f", "#55565a", "#e3e4e8"
BLUE, ORANGE, GRAY, GREEN, RED, PURPLE, TEAL = "#2a6fd6", "#e8743b", "#8a8c91", "#2e9e6b", "#c0392b", "#7d5ba6", "#1aa3a3"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5, "axes.edgecolor": "#b9bcc4", "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.titlesize": 10.5, "axes.titleweight": "bold", "axes.titlecolor": NAVY, "legend.frameon": False, "savefig.dpi": 220})
def style(ax, grid="y"):
    ax.grid(axis=grid, color=GRID, lw=.8); ax.set_axisbelow(True)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
S = pd.read_csv(R + "summary.csv"); C = pd.read_csv(R + "configs_by_split.csv"); KT = pd.read_csv(R + "kind_truth_4splits.csv", index_col=0)
NAMES = {"text": "Text", "table": "Digital\ntable", "mixed": "Text +\ntable", "csv": "CSV", "chart": "Chart", "scan_text": "Scanned\ntext", "scan_table": "Scanned\ntable"}
ORDER = ["text", "mixed", "table", "csv", "chart", "scan_text", "scan_table"]

# ---- Fig 2: where each path pays off
kt = KT.loc[ORDER]; fig, ax = plt.subplots(figsize=(9.4, 3.9)); x = np.arange(len(kt)); w = .26
for j, (col, c, lab) in enumerate((("fast_hits", GRAY, "Fast"), ("medium_hits", ORANGE, "Medium"), ("heavy_hits", BLUE, "Heavy"))):
    v = kt[col] / kt.questions; b = ax.bar(x + (j - 1) * w, v, w - .03, color=c, label=lab)
    for xi, vi in zip(x + (j - 1) * w, v): ax.text(xi, vi + .015, f"{vi:.0%}", ha="center", fontsize=7, color=MUTED)
ax.set_xticks(x, [f"{NAMES[k]}\n{1000 * kt.loc[k, 'heavy_sec'] / kt.loc[k, 'pages']:.0f} ms/page" for k in ORDER], fontsize=8.3)
ax.set_ylim(0, 1.13); ax.set_ylabel("questions whose evidence\nsurvives extraction"); ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(.5, 1.13)); style(ax)
ax.text(1.0, -0.33, "labels under each group: heavy-path cost per page", transform=ax.transAxes, ha="right", fontsize=7.5, color=MUTED)
fig.tight_layout(); fig.savefig(F + "fig2_by_kind.png"); plt.close(fig)

# ---- Fig 3: cost-recall frontier (4-split mean +/- sd)
fig, ax = plt.subplots(figsize=(9.4, 5.2)); style(ax, "both")
def curve(cfg, col, ls, lab, mk, lw=2.0, z=3):
    d = S[S.config == cfg].sort_values("sec_mean")
    ax.errorbar(d.sec_mean, d.recall_mean, yerr=d.recall_std, color=col, ls=ls, lw=lw, marker=mk, ms=4.5, capsize=2, elinewidth=.8, label=lab, zorder=z)
curve("page_oracle", GREEN, "--", "Oracle (true gain and cost)", None, 1.6)
curve("page_rf", BLUE, "-", "Page-level learned router (ours)", "o", 2.4, 4)
curve("doc_rf", ORANGE, "-", "Document-level learned router", "s", 1.8)
curve("page_random", GRAY, "-", "Random pages, same budget", "^", 1.4)
pts = (("uniform_fast", "Fast everywhere", (6, -12)), ("uniform_medium", "Medium everywhere", (16, -22)), ("uniform_heavy", "Heavy everywhere\nand cascade (rule)", (-58, 10)),
       ("doc_heuristic", "Document-\nlevel rule", (6, -22)), ("cascade_med", "", (0, 0)))
for cfg, lab, off in pts:
    r = S[S.config == cfg].iloc[0]; ax.scatter(r.sec_mean, r.recall_mean, s=46, marker="D", color=INK, zorder=5)
    if lab: ax.annotate(lab, (r.sec_mean, r.recall_mean), xytext=off, textcoords="offset points", fontsize=8.2, color=INK, arrowprops=dict(arrowstyle="-", color=MUTED, lw=.6) if cfg == "uniform_medium" else None)
ax.set_xlabel("ingestion cost per test split (CPU seconds; mean of 4 splits, about 400 pages each)"); ax.set_ylabel("answer-evidence recall@5")
ax.set_xlim(-6, 182); ax.set_ylim(0.62, 0.975); ax.legend(loc="lower right", fontsize=8.6)
fig.tight_layout(); fig.savefig(F + "fig3_frontier.png"); plt.close(fig)

# ---- Fig 4: comparative study at equal budget, bootstrap 95% CI
ci = pd.read_csv(R + "bootstrap_ci.csv"); ci = ci[ci.budget_frac.isin([0.15, 0.3, 0.45, 0.7])]
fig, ax = plt.subplots(figsize=(9.4, 3.7)); style(ax); bud = [0.15, 0.3, 0.45, 0.7]; x = np.arange(len(bud)); w = .26
for j, (vs, c, lab) in enumerate((("page_random", GRAY, "vs. random pages"), ("doc_rf", ORANGE, "vs. document-level learned"), ("page_oracle", GREEN, "vs. oracle"))):
    d = ci[ci.vs == vs].set_index("budget_frac").loc[bud]; m = 100 * d.mean_diff.values; lo = 100 * d.ci_lo.values; hi = 100 * d.ci_hi.values
    ax.bar(x + (j - 1) * w, m, w - .04, color=c, label=lab, yerr=[m - lo, hi - m], capsize=3, error_kw=dict(lw=.9, ecolor=INK))
    for xi, mi, l, h in zip(x + (j - 1) * w, m, lo, hi): ax.text(xi, (h + .35) if mi >= 0 else (l - .35), f"{mi:+.1f}", ha="center", va="bottom" if mi >= 0 else "top", fontsize=7.6, color=INK)
ax.axhline(0, color=INK, lw=.8); ax.set_xticks(x, [f"budget β = {int(b * 100)} %" for b in bud]); ax.set_ylabel("recall difference, points\n(ours minus comparator)")
ax.set_ylim(-4.6, 9.6); ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(.5, 1.14), fontsize=8.6)
fig.tight_layout(); fig.savefig(F + "fig4_equal_budget.png"); plt.close(fig)

# ---- Fig 5: router model comparison (a) recall at equal actual cost (b) diagnostics
eq = pd.read_csv(R + "equal_cost_recall.csv"); dg = pd.read_csv(R + "router_diagnostics.csv"); ad = pd.read_csv(R + "budget_adherence.csv", index_col=0)
fig, axs = plt.subplots(1, 2, figsize=(9.6, 3.9), gridspec_kw=dict(width_ratios=[1.15, 1])); MC = {"page_rf": BLUE, "page_gbt": PURPLE, "page_ridge": TEAL}; ML = {"page_rf": "Random forest (ours)", "page_gbt": "Gradient boosting", "page_ridge": "Ridge regression"}
ax = axs[0]; style(ax); cf = [0.2, 0.4, 0.6, 0.8]; x = np.arange(len(cf)); w = .26
for j, m in enumerate(("page_rf", "page_gbt", "page_ridge")):
    d = eq[eq.config == m].set_index("cost_frac").loc[cf]; ax.bar(x + (j - 1) * w, d["mean"], w - .03, color=MC[m], label=ML[m])
    for xi, v in zip(x + (j - 1) * w, d["mean"]): ax.text(xi, v + .004, f"{v:.3f}", ha="center", fontsize=6.4, rotation=90, va="bottom", color=INK)
ax.set_xticks(x, [f"{int(c * 100)} %" for c in cf]); ax.set_xlabel("actual cost, % of heavy-everywhere cost"); ax.set_ylabel("recall@5 at equal actual cost"); ax.set_ylim(0.70, 0.96)
ax.set_title("(a) Recall at equal actual cost", loc="left"); ax.legend(loc="upper left", fontsize=7.8)
ax = axs[1]; style(ax); mets = [("AUC of heavy gain", dg[dg.path == "heavy"].set_index("model").auc_gain), ("Spearman of heavy cost", dg[dg.path == "heavy"].set_index("model").spearman_cost),
                                ("False-upgrade rate (heavy)", dg[dg.path == "heavy"].set_index("model").false_upgrade_rate)]
x = np.arange(len(mets)); w = .26
for j, (m, key) in enumerate((("page_rf", "rf"), ("page_gbt", "gbt"), ("page_ridge", "ridge"))):
    vals = [s[key] for _, s in mets]; ax.bar(x + (j - 1) * w, vals, w - .03, color=MC[m])
    for xi, v in zip(x + (j - 1) * w, vals): ax.text(xi, v + .015, f"{v:.3f}", ha="center", fontsize=6.4, rotation=90, va="bottom", color=INK)
ax.set_xticks(x, ["AUC of\nheavy gain", "Spearman of\nheavy cost", "False-upgrade\nrate (heavy)"], fontsize=8); ax.set_ylim(0, 1.22); ax.set_title("(b) Prediction quality on test pages", loc="left")
ax.text(2, 0.42, "lower is better", ha="center", fontsize=7.4, color=MUTED)
fig.tight_layout(); fig.savefig(F + "fig5_router_models.png"); plt.close(fig)

# ---- Fig 6: what the router upgrades, per page kind
rm = pd.read_csv(R + "routing_by_kind.csv"); fig, axs = plt.subplots(1, 3, figsize=(9.6, 3.3), sharey=True)
for ax, b in zip(axs, (0.15, 0.3, 0.7)):
    d = rm[rm.budget_frac == b].set_index("kind").loc[ORDER[::-1]]; y = np.arange(len(d)); left = np.zeros(len(d))
    for col, c, lab in (("fast", GRAY, "Fast"), ("medium", ORANGE, "Medium"), ("heavy", BLUE, "Heavy")):
        ax.barh(y, d[col], left=left, color=c, label=lab, height=.68); left += d[col].values
    ax.set_yticks(y, [NAMES[k].replace("\n", " ") for k in d.index]); ax.set_xlim(0, 1); ax.set_xticks([0, .5, 1], ["0", "50%", "100%"]); ax.set_title(f"budget β = {int(b * 100)} %", loc="left")
    for s in ("top", "right"): ax.spines[s].set_visible(False)
axs[0].legend(ncol=3, loc="upper left", bbox_to_anchor=(0, 1.32), fontsize=8.4); axs[1].set_xlabel("share of pages routed to each path (4 test splits, 1,605 pages)")
fig.tight_layout(); fig.savefig(F + "fig6_routing_by_kind.png"); plt.close(fig)

# ---- Fig 7: off-the-shelf parser vs ours per kind
p4 = {s: json.load(open(R + f"p4llm/{s}.json")) for s in ("test", "test3")}; pk = pd.read_csv(R + "per_kind_recall.csv")
ours = {k: np.mean([1]) for k in ORDER}
# heavy-everywhere recall per kind on the same two splits
hits = C[(C.config == "uniform_heavy") & (C.split.isin(["test", "test3"]))]
import pickle
per = {k: [0, 0] for k in ORDER}
for sp in ("test", "test3"):
    st = pickle.load(open(R + f"hits/{sp}.pkl", "rb")); qk = st["_meta"]["qkind"]
    for q, h in st[("uniform_heavy", None)]["hits"].items(): per[qk[q]][0] += h; per[qk[q]][1] += 1
fig, ax = plt.subplots(figsize=(9.4, 3.7)); style(ax); x = np.arange(len(ORDER)); w = .36
v1 = [per[k][0] / per[k][1] for k in ORDER]; v2 = [np.mean([p4[s][f"recall_{k}"] for s in p4]) for k in ORDER]
ax.bar(x - w / 2, v1, w - .03, color=BLUE, label="Our heavy path (structure-preserving)"); ax.bar(x + w / 2, v2, w - .03, color=RED, label="PyMuPDF4LLM everywhere (off-the-shelf)")
for xi, a, b in zip(x, v1, v2): ax.text(xi - w / 2, a + .015, f"{a:.0%}", ha="center", fontsize=7.2, color=INK); ax.text(xi + w / 2, b + .015, f"{b:.0%}", ha="center", fontsize=7.2, color=INK)
ax.set_xticks(x, [NAMES[k] for k in ORDER], fontsize=8.3); ax.set_ylim(0, 1.15); ax.set_ylabel("answer-evidence recall@5"); ax.legend(ncol=2, loc="upper center", bbox_to_anchor=(.5, 1.14), fontsize=8.4)
fig.tight_layout(); fig.savefig(F + "fig7_offshelf.png"); plt.close(fig)

# ---- Fig 8: aggregate queries
ag = json.load(open(R + "agg_results.json")); fig, ax = plt.subplots(figsize=(6.2, 3.2)); style(ax); ks = ["sum", "argmax", "count"]; x = np.arange(4); w = .36
rag = [ag[k]["rag"] for k in ks]; sql = [ag[k]["sql"] for k in ks]; n = [ag[k]["n"] for k in ks]
rag.append(sum(r * m for r, m in zip(rag, n)) / sum(n)); sql.append(sum(r * m for r, m in zip(sql, n)) / sum(n))
ax.bar(x - w / 2, rag, w - .03, color=GRAY, label="Chunk retrieval (top-5) + perfect reader"); ax.bar(x + w / 2, sql, w - .03, color=BLUE, label="SQL table store")
for xi, a, b in zip(x, rag, sql): ax.text(xi - w / 2, a + .02, f"{a:.1%}", ha="center", fontsize=7.4); ax.text(xi + w / 2, b + .02, f"{b:.0%}", ha="center", fontsize=7.4)
ax.set_xticks(x, ["Sum", "Argmax", "Count above\nthreshold", "All\n(n = 360)"]); ax.set_ylim(0, 1.22); ax.set_ylabel("correct answers"); ax.legend(loc="upper center", ncol=1, fontsize=8, bbox_to_anchor=(.5, 1.2))
fig.tight_layout(); fig.savefig(F + "fig8_aggregate.png"); plt.close(fig)

# ---- Fig 9: retriever ablation (heavy extraction fixed; test split)
ab = pd.read_csv(R + "ablation.csv"); ab = ab[ab.split == "test"].set_index("variant")
order = ["dense (LSA)", "tfidf", "bm25+tfidf+dense", "dense+graph", "bm25", "bm25+tfidf", "all four", "graph (PPR)", "bm25+tfidf+graph"]
lab = {"dense (LSA)": "Dense (LSA)", "tfidf": "TF-IDF", "bm25+tfidf+dense": "BM25+TF-IDF+dense", "dense+graph": "Dense+graph", "bm25": "BM25", "bm25+tfidf": "BM25+TF-IDF",
       "all four": "All four", "graph (PPR)": "Entity graph (PPR)", "bm25+tfidf+graph": "BM25+TF-IDF+graph (ours)"}
fig, ax = plt.subplots(figsize=(9.4, 3.9)); style(ax, "x"); y = np.arange(len(order)); h = .27
for j, (col, c, l) in enumerate((("recall5", NAVY, "Recall@5"), ("mrr10", BLUE, "MRR@10"), ("ndcg10", "#7fb0f0", "nDCG@10"))):
    v = ab.loc[order, col].values; ax.barh(y + (1 - j) * h, v, h - .03, color=c, label=l)
    for yi, vi in zip(y + (1 - j) * h, v): ax.text(vi + .005, yi, f"{vi:.3f}", va="center", fontsize=6.6, color=INK)
ax.set_yticks(y, [lab[o] for o in order], fontsize=8.3); ax.set_xlim(0.4, 1.02); ax.legend(ncol=3, loc="lower right", fontsize=8.2)
ax.set_xlabel("score on the test split (extraction fixed to the heavy path)")
fig.tight_layout(); fig.savefig(F + "fig9_ablation.png"); plt.close(fig); print("figures ok")
