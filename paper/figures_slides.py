"""Slide versions of the result charts: same data as figures.py, larger fonts, fewer labels, 1.8:1 aspect to fill the deck's frames."""
import json, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
R = "results/"; O = "figures/slides/"; import os; os.makedirs(O, exist_ok=True)
INK, MUTED, GRID = "#12202F", "#4A5563", "#E3E4E8"
TEAL, ORANGE, GRAY, GREEN, NAVY, PURPLE = "#0B6E70", "#E8743B", "#8A8C91", "#2E9E6B", "#12202F", "#7D5BA6"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13, "axes.edgecolor": "#B9BCC4", "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                     "axes.titlesize": 14, "axes.titleweight": "bold", "axes.titlecolor": INK, "legend.frameon": False, "savefig.dpi": 250})
FS = (6.5, 3.6)
def style(ax, grid="y"):
    ax.grid(axis=grid, color=GRID, lw=.9); ax.set_axisbelow(True)
    for s in ("top", "right"): ax.spines[s].set_visible(False)
S = pd.read_csv(R + "summary.csv"); KT = pd.read_csv(R + "kind_truth_4splits.csv", index_col=0)

# 1) cost-recall frontier
fig, ax = plt.subplots(figsize=FS); style(ax, "both")
for cfg, col, ls, lab, mk, lw in (("page_oracle", GREEN, "--", "Oracle", None, 1.8), ("page_rf", TEAL, "-", "Ours (page-level)", "o", 3.0),
                                  ("doc_rf", ORANGE, "-", "Document-level", "s", 2.0), ("page_random", GRAY, "-", "Random pages", "^", 1.6)):
    d = S[S.config == cfg].sort_values("sec_mean"); ax.plot(d.sec_mean, d.recall_mean, color=col, ls=ls, lw=lw, marker=mk, ms=5, label=lab, zorder=3)
for cfg, lab, off in (("uniform_fast", "Fast everywhere", (8, -16)), ("uniform_heavy", "Heavy everywhere", (-118, 7))):
    r = S[S.config == cfg].iloc[0]; ax.scatter(r.sec_mean, r.recall_mean, s=70, marker="D", color=INK, zorder=5); ax.annotate(lab, (r.sec_mean, r.recall_mean), xytext=off, textcoords="offset points", fontsize=11, color=INK)
ax.set_xlabel("ingestion cost (CPU seconds per ~400 pages)"); ax.set_ylabel("answer-evidence recall"); ax.set_xlim(-6, 172); ax.set_ylim(0.63, 0.96)
ax.legend(loc="lower right", fontsize=11); fig.tight_layout(); fig.savefig(O + "frontier.png"); plt.close(fig)

# 2) where each path pays off
order = ["text", "table", "csv", "chart", "scan_text", "scan_table"]; names = {"text": "Text", "table": "Digital\ntable", "csv": "CSV", "chart": "Chart", "scan_text": "Scanned\ntext", "scan_table": "Scanned\ntable"}
kt = KT.loc[order]; fig, ax = plt.subplots(figsize=FS); style(ax); x = np.arange(len(kt)); w = .27
for j, (col, c, lab) in enumerate((("fast_hits", GRAY, "Fast"), ("medium_hits", ORANGE, "Medium"), ("heavy_hits", TEAL, "Heavy"))):
    ax.bar(x + (j - 1) * w, kt[col] / kt.questions, w - .03, color=c, label=lab)
ax.set_xticks(x, [names[k] for k in order], fontsize=11.5); ax.set_ylim(0, 1.18); ax.set_yticks([0, .25, .5, .75, 1], ["0", "25%", "50%", "75%", "100%"])
ax.set_ylabel("evidence that survives"); ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(.5, 1.12), fontsize=11.5)
ax.set_title("Only the heavy path reads scans and charts", loc="left", pad=26, fontsize=13)
fig.tight_layout(); fig.savefig(O + "by_kind.png"); plt.close(fig)

# 3) equal-budget comparison
ci = pd.read_csv(R + "bootstrap_ci.csv"); bud = [0.15, 0.3, 0.45, 0.7]; fig, ax = plt.subplots(figsize=FS); style(ax); x = np.arange(4); w = .27
for j, (vs, c, lab) in enumerate((("page_random", GRAY, "vs random pages"), ("doc_rf", ORANGE, "vs document-level"), ("page_oracle", GREEN, "vs oracle"))):
    d = ci[ci.vs == vs].set_index("budget_frac").loc[bud]; m = 100 * d.mean_diff.values
    ax.bar(x + (j - 1) * w, m, w - .04, color=c, label=lab, yerr=[m - 100 * d.ci_lo.values, 100 * d.ci_hi.values - m], capsize=3, error_kw=dict(lw=1, ecolor=INK))
ax.axhline(0, color=INK, lw=.9); ax.set_xticks(x, [f"β = {int(b * 100)}%" for b in bud]); ax.set_ylabel("recall gain (points)"); ax.set_ylim(-4.5, 9.5)
ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(.5, 1.13), fontsize=10.5); ax.set_title("Ours minus comparator, same budget (95% CI)", loc="left", pad=26, fontsize=13)
fig.tight_layout(); fig.savefig(O + "equal_budget.png"); plt.close(fig)

# 4) router model families
dg = pd.read_csv(R + "router_diagnostics.csv"); h = dg[dg.path == "heavy"].set_index("model"); F = json.load(open("facts.json"))
mets = [("AUC of\nheavy gain", "auc_gain", 1), ("Spearman of\nheavy cost", "spearman_cost", 1), ("False upgrades\n(heavy, %)", "false_upgrade_rate", 100)]
fig, ax = plt.subplots(figsize=FS); style(ax); x = np.arange(3); w = .27
for j, (m, c, lab) in enumerate((("rf", TEAL, "Random forest"), ("gbt", PURPLE, "Gradient boosting"), ("ridge", ORANGE, "Ridge"))):
    vals = [h.loc[m, k] * (1 if s == 1 else 1) for _, k, s in mets]; ax.bar(x + (j - 1) * w, vals, w - .03, color=c, label=lab)
    for xi, (lbl, k, s), v in zip(x + (j - 1) * w, mets, vals): ax.text(xi, v + .02, f"{v:.2f}" if s == 1 else f"{100 * v:.0f}%", ha="center", fontsize=9.5, color=INK)
ax.set_xticks(x, [m[0] for m in mets], fontsize=11.5); ax.set_ylim(0, 1.25); ax.set_yticks([0, .5, 1])
ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(.5, 1.13), fontsize=10.5); ax.set_title("Router models: same recall, different prediction quality", loc="left", pad=26, fontsize=13)
fig.tight_layout(); fig.savefig(O + "models.png"); plt.close(fig); print("ok")
