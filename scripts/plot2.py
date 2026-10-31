"""Final figure: 4-split mean +/- std recall vs mean cost; cascade, heavy, off-the-shelf parser as reference points."""
import pandas as pd, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
INK, MUTED, GRID, BLUE, ORANGE, GRAY = "#0b0b0b", "#52514e", "#e4e3df", "#2a78d6", "#eb6834", "#8a8984"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": GRID, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})
ms = pd.read_csv("multiseed.csv"); fr = pd.read_csv("frontier.csv"); bl = pd.read_csv("baseline_pymupdf4llm.csv")
allr = pd.concat([ms, fr]).drop_duplicates(["split", "config", "budget_frac"])
agg = lambda cfg: allr[allr.config == cfg].groupby("budget_frac").agg(r=("recall", "mean"), sd=("recall", "std"), s=("sec", "mean")).reset_index().sort_values("s")
fig, ax = plt.subplots(figsize=(9.6, 5.8), dpi=170); ax.grid(color=GRID, lw=.8); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
for cfg, col, ls, lab, mk, off in (("page_oracle", GRAY, "--", "oracle", None, (-52, 7)), ("page_random", GRAY, "-", "random pages", "o", (6, -12)), ("doc_learned", ORANGE, "-", "document-level, learned", "s", (6, -16)), ("page_learned", BLUE, "-", "", "o", (0, 0))):
    d = agg(cfg); ax.errorbar(d.s, d.r, yerr=d.sd, color=col, ls=ls, lw=2.2 if cfg in ("page_learned", "doc_learned") else 1.4, marker=mk, ms=5.5, mfc=col, mec="#fcfcfb", mew=1.2, capsize=2.5, elinewidth=1, alpha=1 if cfg == "page_learned" else .9, zorder=3)
    ax.annotate(lab, (d.s.iloc[-1], d.r.iloc[-1]), xytext=off, textcoords="offset points", color=col if cfg not in ("page_oracle", "page_random") else MUTED, fontsize=10, fontweight="bold" if cfg == "page_learned" else None)
pts = [("fast everywhere", allr[allr.config == "uniform_fast"], (7, 5)), ("heavy everywhere", allr[allr.config == "uniform_heavy"], (9, -3)), ("cascade (rule)", ms[ms.config == "cascade_t0.25_heavy"], (-62, 11))]
for lab, df, off in pts: ax.scatter(df.sec.mean(), df.recall.mean(), s=75, marker="D", color=INK, zorder=4); ax.annotate(lab, (df.sec.mean(), df.recall.mean()), xytext=off, textcoords="offset points", color=INK, fontsize=9)
ax.scatter(bl.sec.mean(), bl.recall.mean(), s=85, marker="X", color="#c0392b", zorder=4); ax.annotate("pymupdf4llm everywhere (off-the-shelf)", (bl.sec.mean(), bl.recall.mean()), xytext=(-250, -4), textcoords="offset points", color="#c0392b", fontsize=9)
ax.text(24, 0.915, "page-level, learned (ours)", color=BLUE, fontsize=11, fontweight="bold")
ax.text(250, 0.866, "mean of 2 splits", color="#c0392b", fontsize=8, ha="center")
ax.set_xlabel("ingestion cost per test corpus (CPU seconds, mean of 4 splits, ~400 pages each)"); ax.set_ylabel("answer-evidence recall (mean ± sd over 4 splits)")
ax.set_title("Learned page-level routing: budget control, near-zero loss at the top end", loc="left", color=INK, fontsize=13, fontweight="bold"); ax.set_ylim(0.62, 1.0); ax.set_xlim(-5, 270)
fig.tight_layout(); fig.savefig("pareto_multiseed.png"); print("ok")
