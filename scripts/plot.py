"""Figures for the report/slides: (1) cost-vs-recall Pareto, (2) where each extraction path earns its cost, per page kind."""
import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

INK, MUTED, GRID = "#0b0b0b", "#52514e", "#e4e3df"
BLUE, ORANGE, GRAY = "#2a78d6", "#eb6834", "#8a8984"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})

df = pd.read_csv("results.csv")
fig, ax = plt.subplots(figsize=(9, 5.4), dpi=170)
ax.grid(color=GRID, lw=.8); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
for cfg, col, ls, lab, mk in (("page_oracle", GRAY, "--", "oracle (upper bound)", None), ("doc_learned", ORANGE, "-", "doc-level, learned", "s"), ("page_learned", BLUE, "-", "page-level, learned (ours)", "o")):
    d = df[df.config == cfg].sort_values("total_sec")
    ax.plot(d.total_sec, d.hybrid_recall, color=col, ls=ls, lw=2.2, marker=mk, ms=6, mfc=col, mec="#fcfcfb", mew=1.5, zorder=3)
    r = d.iloc[-1]; ax.annotate(lab, (r.total_sec, r.hybrid_recall), xytext={"page_oracle": (8, 4), "doc_learned": (-24, -18), "page_learned": (-150, 14)}[cfg], textcoords="offset points", color=col if cfg != "page_oracle" else MUTED, fontsize=10, fontweight="bold" if cfg == "page_learned" else None)
rnd = df[df.config == "page_random"].sort_values("total_sec")
if len(rnd): ax.plot(rnd.total_sec, rnd.hybrid_recall, color=GRAY, lw=1.4, marker="o", ms=4, alpha=.8); ax.annotate("random pages", (rnd.total_sec.iloc[-1], rnd.hybrid_recall.iloc[-1]), xytext=(8, -12), textcoords="offset points", color=MUTED, fontsize=9)
for cfg, lab in (("uniform_fast", "fast everywhere"), ("uniform_medium", "medium everywhere"), ("uniform_heavy", "heavy everywhere"), ("doc_heuristic", "doc-level rule (synopsis-style)")):
    r = df[df.config == cfg].iloc[0]; ax.scatter(r.total_sec, r.hybrid_recall, s=70, marker="D", color=INK, zorder=4)
    ax.annotate(lab, (r.total_sec, r.hybrid_recall), xytext=(7, 6) if cfg != "doc_heuristic" else (-60, -20), textcoords="offset points", color=INK, fontsize=9)
ax.set_xlabel("ingestion cost, CPU seconds for the whole test corpus (387 pages)"); ax.set_ylabel("answer-evidence recall (hybrid retrieval)")
ax.set_title("At every budget, page-level routing recovers the most evidence", loc="left", color=INK, fontsize=13, fontweight="bold")
ax.set_ylim(0.6, 1.0); ax.set_xlim(-5, 215)
fig.tight_layout(); fig.savefig("pareto.png"); plt.close(fig)

kt = pd.read_csv("kind_truth.csv", index_col=0)
order = [k for k in ("text", "mixed", "table", "csv", "chart", "scan_text", "scan_table") if k in kt.index]; kt = kt.loc[order]
fig, ax = plt.subplots(figsize=(10, 4.8), dpi=170); w = .27; x = np.arange(len(kt))
for j, (col, c, lab) in enumerate((("fast_hits", GRAY, "fast"), ("medium_hits", ORANGE, "medium"), ("heavy_hits", BLUE, "heavy"))):
    v = kt[col] / kt.questions; ax.bar(x + (j - 1) * w, v, w - .03, color=c, label=lab)
    for xi, vi in zip(x + (j - 1) * w, v): ax.text(xi, vi + .015, f"{vi:.0%}", ha="center", fontsize=6.5, color=MUTED)
ax.set_xticks(x, [f"{k}\n(heavy {kt.loc[k, 'heavy_sec'] / kt.loc[k, 'pages'] * 1000:.1f} ms/page)" for k in order], fontsize=8.5)
ax.set_ylim(0, 1.12); ax.set_ylabel("questions whose evidence survives extraction"); ax.grid(axis="y", color=GRID); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.legend(frameon=False, ncol=3, loc="upper center", bbox_to_anchor=(.5, 1.12)); fig.tight_layout(); fig.savefig("by_kind.png"); plt.close(fig); print("saved pareto.png, by_kind.png")
