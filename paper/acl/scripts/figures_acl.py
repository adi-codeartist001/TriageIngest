"""Figures for the ACL and IEEE versions, Times-like font. Sizes and output folder come from the environment:
  ACL  (default):  python paper/acl/scripts/figures_acl.py                       (column 3.03 in, text 6.3 in)
  IEEE:            FIG_COL=3.45 FIG_FULL=7.0 FIG_OUT=paper/ieee/figures python paper/acl/scripts/figures_acl.py
All data are read from paper/results/ (main four-split run) and paper/acl/results/ (new analyses)."""
import os, json, pathlib, numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.patches import Rectangle

# Liberation Serif: metric-compatible with Times, TrueType, so it embeds as Type 42 (no Type 3 fonts in the PDF)
for p in pathlib.Path("/usr/share/fonts/truetype").rglob("LiberationSerif-*.ttf"): font_manager.fontManager.addfont(str(p))
R = pathlib.Path("paper/results"); A = pathlib.Path("paper/acl/results"); F = pathlib.Path(os.environ.get("FIG_OUT", "paper/acl/figures")); F.mkdir(parents=True, exist_ok=True)
THUMBS = pathlib.Path("paper/acl/figures/case_pages")
INK, MUTED, GRID = "#1f1f1f", "#5a5a5a", "#e6e6e6"
FAST, MED, HEAVY, OURS, DOC, RAND, ORACLE = "#9a9a9a", "#e8743b", "#2a6fd6", "#2a6fd6", "#e8743b", "#8a8c91", "#2e9e6b"
plt.rcParams.update({"font.family": "Liberation Serif", "font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "legend.fontsize": 7, "axes.edgecolor": "#9a9a9a", "axes.linewidth": .6, "xtick.color": MUTED, "ytick.color": MUTED,
                     "xtick.major.width": .6, "ytick.major.width": .6, "legend.frameon": False, "savefig.dpi": 300, "pdf.fonttype": 42, "mathtext.fontset": "custom", "mathtext.rm": "Liberation Serif", "mathtext.it": "Liberation Serif:italic", "mathtext.bf": "Liberation Serif:bold"})
COL, FULL = float(os.environ.get("FIG_COL", 3.03)), float(os.environ.get("FIG_FULL", 6.3))
NAMES = {"text": "Text", "mixed": "Text+\ntable", "table": "Digital\ntable", "csv": "CSV", "chart": "Chart", "scan_text": "Scanned\ntext", "scan_table": "Scanned\ntable"}
ORDER = ["text", "mixed", "table", "csv", "chart", "scan_text", "scan_table"]


def style(ax, grid="y"):
    ax.grid(axis=grid, color=GRID, lw=.5); ax.set_axisbelow(True)
    for s in ("top", "right"): ax.spines[s].set_visible(False)


def save(fig, name): fig.savefig(F / f"{name}.pdf", bbox_inches="tight", pad_inches=0.02); plt.close(fig); print("wrote", name)


# ---------------------------------------------------------------- where each path pays off
KT = pd.read_csv(R / "kind_truth_4splits.csv", index_col=0).loc[ORDER]
fig, ax = plt.subplots(figsize=(COL, 1.85)); style(ax); x = np.arange(len(ORDER)); w = .27
for j, (col, c, lab) in enumerate((("fast_hits", FAST, "Fast"), ("medium_hits", MED, "Medium"), ("heavy_hits", HEAVY, "Heavy"))):
    v = KT[col] / KT.questions; ax.bar(x + (j - 1) * w, v, w - .02, color=c, label=lab, lw=0)
ms = lambda v: f"{v / 1000:.1f} s" if v >= 500 else (f"{v:.0f} ms" if v >= 10 else f"{v:.1f} ms")
ax.set_xticks(x, [f"{NAMES[k]}\n{ms(1000 * KT.loc[k, 'heavy_sec'] / KT.loc[k, 'pages'])}" for k in ORDER], fontsize=6.4)
ax.set_ylim(0, 1.05); ax.set_yticks([0, .5, 1], ["0%", "50%", "100%"]); ax.set_ylabel("evidence survives")
ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(.5, 1.0), handlelength=1, columnspacing=1)
save(fig, "survival_by_type")

# ---------------------------------------------------------------- cost-recall frontier
S = pd.read_csv(R / "summary.csv")
fig, ax = plt.subplots(figsize=(COL, 2.25)); style(ax, "both")
for cfg, c, ls, lab, mk, lw in (("page_oracle", ORACLE, "--", "Oracle (true gain and cost)", None, 1.0),
                                ("page_rf", OURS, "-", "TriageIngest (page level)", "o", 1.5),
                                ("doc_rf", DOC, "-", "Same router, document level", "s", 1.0),
                                ("page_random", RAND, ":", "Random pages, same budget", "^", 1.0)):
    d = S[S.config == cfg].sort_values("sec_mean")
    ax.plot(d.sec_mean, d.recall_mean, color=c, ls=ls, lw=lw, marker=mk, ms=2.6, label=lab, zorder=3 if cfg == "page_rf" else 2)
for cfg, lab, off, ha in (("uniform_fast", "fast everywhere", (5, -2), "left"), ("uniform_medium", "medium everywhere", (5, -8), "left"),
                          ("uniform_heavy", "heavy everywhere\n(= cascade)", (-4, 4), "right"), ("doc_heuristic", "document\nrule", (2, -16), "center")):
    r = S[S.config == cfg].iloc[0]; ax.scatter(r.sec_mean, r.recall_mean, s=12, marker="D", color=INK, zorder=5)
    ax.annotate(lab, (r.sec_mean, r.recall_mean), xytext=off, textcoords="offset points", fontsize=6.4, color=INK, ha=ha)
ax.set_xlabel("ingestion time (seconds per split of about 400 pages)", fontsize=7); ax.set_ylabel("answer-evidence recall@5")
ax.set_xlim(-5, 172); ax.set_ylim(0.63, 0.96); ax.legend(loc="lower right", handlelength=1.6, fontsize=6.4)
save(fig, "frontier")

# ---------------------------------------------------------------- routing by page type (appendix)
rm = pd.read_csv(R / "routing_by_kind.csv"); fig, axs = plt.subplots(3, 1, figsize=(COL, 3.5), sharex=True)
for ax, b in zip(axs, (0.15, 0.3, 0.7)):
    d = rm[rm.budget_frac == b].set_index("kind").loc[ORDER[::-1]]; y = np.arange(len(d)); left = np.zeros(len(d))
    for col, c, lab in (("fast", FAST, "Fast"), ("medium", MED, "Medium"), ("heavy", HEAVY, "Heavy")):
        ax.barh(y, d[col], left=left, color=c, label=lab, height=.72, lw=0); left += d[col].values
    ax.set_yticks(y, [NAMES[k].replace("\n", " ") for k in d.index], fontsize=6.6); ax.set_xlim(0, 1); ax.set_xticks([0, .5, 1], ["0", "50%", "100%"])
    ax.set_title(f"budget $\\beta$ = {int(b * 100)}%", fontsize=7.5, loc="left", pad=2)
    for s_ in ("top", "right"): ax.spines[s_].set_visible(False)
axs[0].legend(ncol=3, loc="lower right", bbox_to_anchor=(1, 1.05), handlelength=1)
fig.tight_layout(h_pad=0.6)
save(fig, "routing_by_type")

# ---------------------------------------------------------------- case study (one test document, corpus plan at beta = 30%)
C = json.load(open(A / "case.json")); P = C["pages"]; pc = {"fast": FAST, "medium": MED, "heavy": HEAVY}
LBL = {"text": "text", "mixed": "text + table", "table": "digital table", "csv": "CSV", "chart": "chart", "scan_text": "scanned text", "scan_table": "scanned table"}
fig, axs = plt.subplots(1, len(P), figsize=(FULL, 2.15), gridspec_kw=dict(wspace=.10))
for ax, p in zip(axs, P):
    im = plt.imread(THUMBS / f"t{p['page']:02d}.png"); ax.imshow(im, interpolation="lanczos"); ax.set_xticks([]); ax.set_yticks([])
    for s_ in ax.spines.values(): s_.set_edgecolor(pc[p["path"]]); s_.set_linewidth(2.4)
    ax.set_title(f"p{p['page']}\n{LBL[p['kind']]}", fontsize=6.8, pad=2, linespacing=1.0)
    g = p["pred_gain_heavy"]; c = p["pred_cost_heavy_ms"]; cs = f"{c / 1000:.1f} s" if c >= 1000 else f"{c:.0f} ms"
    ax.text(.5, -.04, f"{p['words']} words, {p['images']} img\n+{g:.1f} q, {cs}", transform=ax.transAxes, ha="center", va="top", fontsize=6.0, color=MUTED, linespacing=1.05)
    ok = f"{p['fast_found']}/{p['n_q']} \u2192 {p['routed_found']}/{p['n_q']}"
    ax.text(.5, -.27, ok, transform=ax.transAxes, ha="center", va="top", fontsize=6.6, color=INK, fontweight="bold" if p["routed_found"] > p["fast_found"] else "normal")
    ax.text(.5, -.39, p["path"].upper(), transform=ax.transAxes, ha="center", va="top", fontsize=6.4, color=pc[p["path"]], fontweight="bold")
save(fig, "case_study")

# ---------------------------------------------------------------- page mix: share of pages vs share of heavy-path time
fig, ax = plt.subplots(figsize=(COL, 1.75)); style(ax); x = np.arange(len(ORDER)); w = .38
pg = KT.pages / KT.pages.sum(); ht = KT.heavy_sec / KT.heavy_sec.sum()
ax.bar(x - w / 2, pg, w - .03, color="#b9c4d6", label="share of test pages", lw=0); ax.bar(x + w / 2, ht, w - .03, color=HEAVY, label="share of heavy-path time", lw=0)
for xi, a, b in zip(x, pg, ht):
    ax.text(xi - w / 2, a + .012, f"{100 * a:.0f}", ha="center", fontsize=5.8, color=MUTED); ax.text(xi + w / 2, b + .012, f"{100 * b:.0f}", ha="center", fontsize=5.8, color=MUTED)
ax.set_xticks(x, [NAMES[k] for k in ORDER], fontsize=6.4); ax.set_ylim(0, .46); ax.set_yticks([0, .2, .4], ["0%", "20%", "40%"])
ax.legend(ncol=2, loc="lower center", bbox_to_anchor=(.5, 1.0), handlelength=1, columnspacing=1)
save(fig, "page_mix")

# ---------------------------------------------------------------- equal budget: paired differences with 95% bootstrap intervals
ci = pd.read_csv(R / "bootstrap_ci.csv"); bud = [0.15, 0.3, 0.45, 0.7]
fig, ax = plt.subplots(figsize=(COL, 1.9)); style(ax); x = np.arange(len(bud)); w = .26
for j, (vs, c, lab) in enumerate((("page_random", RAND, "vs. random pages"), ("doc_rf", DOC, "vs. document level"), ("page_oracle", ORACLE, "vs. oracle"))):
    d = ci[ci.vs == vs].set_index("budget_frac").loc[bud]; m = 100 * d.mean_diff.values; lo = 100 * d.ci_lo.values; hi = 100 * d.ci_hi.values
    ax.bar(x + (j - 1) * w, m, w - .04, color=c, label=lab, yerr=[m - lo, hi - m], capsize=2, error_kw=dict(lw=.6, ecolor=INK), lw=0)
ax.axhline(0, color=INK, lw=.6); ax.set_xticks(x, [f"$\\beta$ = {int(100 * b)}%" for b in bud]); ax.set_ylabel("recall difference (points)")
ax.set_ylim(-4.5, 9); ax.legend(ncol=3, loc="lower center", bbox_to_anchor=(.5, 1.0), handlelength=1, columnspacing=.8, fontsize=6.4)
save(fig, "equal_budget")

# ---------------------------------------------------------------- scanned tables: rule removal and scan quality
ru = json.load(open(A / "rules.json")); sq = json.load(open(A / "scan_quality.json")); val = lambda s_: float(s_.replace("\\%", ""))
fig, ax = plt.subplots(figsize=(COL, 1.7)); style(ax)
labs = ["rules kept\n(plain OCR)", "rules removed\n(ours)", "normal scans\n150 dpi", "poor scans\n100 dpi"]
vals = [100 * ru["rules_kept"]["evidence"], 100 * ru["rules_removed"]["evidence"], val(sq["sqTabNormalEv"]), val(sq["sqTabPoorEv"])]
cols = [FAST, HEAVY, HEAVY, "#c0392b"]; ax.bar(range(4), vals, .62, color=cols, lw=0)
for i, v in enumerate(vals): ax.text(i, v + 2, f"{v:.1f}%", ha="center", fontsize=6.6, color=INK)
ax.axvline(1.5, color=GRID, lw=1); ax.text(.5, 112, "all scanned tables", ha="center", fontsize=6.6, color=MUTED); ax.text(2.5, 112, "rules removed, by quality", ha="center", fontsize=6.6, color=MUTED)
ax.set_xticks(range(4), labs, fontsize=6.4); ax.set_ylim(0, 120); ax.set_yticks([0, 50, 100], ["0%", "50%", "100%"]); ax.set_ylabel("evidence survives")
save(fig, "scanned_tables")
print("figures done")
