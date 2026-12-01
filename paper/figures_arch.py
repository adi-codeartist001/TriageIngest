"""Figure 1: methodology / architecture diagram (matches src/pipeline.py, src/router.py)."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
NAVY = "#1b2a4a"; EDGE = "#33415c"
plt.rcParams.update({"font.family": "DejaVu Sans", "mathtext.fontset": "dejavusans"})
fig, ax = plt.subplots(figsize=(12, 6.6), dpi=220); ax.set_xlim(0, 120); ax.set_ylim(0, 66); ax.axis("off")

def box(x, y, w, h, title, lines, fc, fs=8.6, tfs=9.6):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.35,rounding_size=1.2", fc=fc, ec=EDGE, lw=1.1, zorder=2))
    ax.text(x + w / 2, y + h - 1.6, title, ha="center", va="top", fontsize=tfs, fontweight="bold", color=NAVY, zorder=3)
    ax.text(x + w / 2, y + h - 4.6, "\n".join(lines), ha="center", va="top", fontsize=fs, color="#222", linespacing=1.32, zorder=3)
    return (x, y, w, h)

def arrow(p, q, style="-|>", color=EDGE, ls="-", rad=0.0, lw=1.2):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=11, color=color, lw=lw, ls=ls, connectionstyle=f"arc3,rad={rad}", zorder=1))

def panel(x, y, w, h, label, fc, ls):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.5", fc=fc, ec="#9aa5b8", lw=1.0, ls=ls, zorder=0))
    ax.text(x + 1.2, y + h - 1.0, label, ha="left", va="top", fontsize=9.4, fontweight="bold", color=NAVY)

# ---------- top row: online ingestion
panel(0.8, 33.5, 118.4, 31.7, "A.  ONLINE INGESTION  (every page of the corpus)", "white", "--")
src = box(2.5, 39, 15, 21, "1. Sources", ["digital PDF pages", "scanned pages", "charts / figures", "CSV files", "", "unit = one page"], "#e8eef8")
prof = box(21.5, 39, 18.5, 21, "2. Profiler", ["11 cheap features $x_u$:", "words, lines, digit ratio,", "numeric-line fraction,", "image count and area,", "drawings, text layer,", "CSV flag  (no OCR)"], "#fdf3d8")
rout = box(44, 43, 22, 17, "3. Learned router", ["random forests predict", r"gain $\hat g_u(\ell)$ and cost $\hat c_u(\ell)$", r"greedy planner on $\rho=\Delta\hat g/\Delta\hat c$", r"until extra cost $\leq B$"], "#f9dede")
bud = box(47.5, 35.2, 15, 5.4, "Budget B", [], "white", tfs=9)
ax.text(55, 36.4, r"$B=\beta\,(C_{heavy}-C_{fast})$", ha="center", va="center", fontsize=8.2, color="#222")
f = box(71, 54.0, 25, 9.6, "FAST  (ℓ = 0)", ["text layer, 120-word chunks", "with 20-word overlap"], "#e6f4e6")
m = box(71, 44.5, 25, 8.4, "MEDIUM  (ℓ = 1)", ["table detection, cells rebuilt", "from word boxes, header kept"], "#cfe9cf")
h = box(71, 34.6, 25, 8.8, "HEAVY  (ℓ = 2)", ["Col=value rows + SQL store; OCR", "of scans (rule removal) and charts"], "#a9d8a9", fs=7.7)
st = box(100.5, 39, 17, 21, "4. Unified store", ["chunks in one format", "for every path", "", "+ recovered tables", "", "routing log"], "#ece4f6")
for a, b in ((src, prof), (prof, rout)): arrow((a[0] + a[2] + 0.5, 49.5), (b[0] - 0.5, 49.5))
arrow((55, 40.9), (55, 42.6), ls="--")
for y in (58.8, 48.7, 39.0): arrow((66.5, 51.5), (70.6, y))
for y in (58.8, 48.7, 39.0): arrow((96.4, y), (100.1, 49.5))

# ---------- bottom-left: offline calibration
panel(0.8, 1.0, 53.5, 30.0, "B.  OFFLINE CALIBRATION  (run once)", "#f3f4f7", "-")
c1 = box(2.5, 15.5, 22.5, 10.5, "Calibration split", ["290 pages, 682 questions", "(disjoint seed, never tested)"], "white", fs=8.2)
c2 = box(29.5, 15.5, 22.5, 10.5, "Run all three paths", ["on every page;", "time each (seconds)"], "white", fs=8.2)
c3 = box(2.5, 2.8, 22.5, 10.0, "Labels per page", [r"gain $g_u(\ell)$: extra answers vs. fast", r"cost $c_u(\ell)$: measured seconds"], "white", fs=7.4)
c4 = box(29.5, 2.8, 22.5, 10.0, "Fit 4 random forests", ["gain and log-cost of", "medium and heavy (T = 300)"], "white", fs=8.2)
arrow((25.4, 20.7), (29.1, 20.7)); arrow((40.7, 15.1), (13.7, 13.2), rad=0.0); arrow((25.4, 7.8), (29.1, 7.8))
arrow((52.4, 8.0), (60.0, 42.6), color="#b23a3a", ls="--", rad=0.25, lw=1.3)
ax.text(57.3, 22.5, "trained\nrouter", color="#b23a3a", fontsize=8.4, ha="left", va="center")

# ---------- bottom-right: retrieval
panel(64.5, 1.0, 54.7, 30.0, "C.  RETRIEVAL  (per question)", "white", "--")
q = box(66.5, 12.0, 12.5, 7.5, "User question", [], "white", tfs=9)
idx = box(83.0, 16.8, 19.4, 11.4, "5. Hybrid index", ["BM25 + TF-IDF (1-2 grams)", "entity graph, 2-hop PPR", "fused by RRF (k = 60)"], "#dbe8f8", fs=7.5)
sq = box(83.0, 3.0, 19.4, 10.6, "SQL table store", ["entity + column → cell", "sum / argmax / count"], "#dbe8f8", fs=7.9)
an = box(104.9, 11.8, 12.0, 12.0, "6. Evidence", ["top-5 chunks", "or exact", "table value"], "#fff2bf", fs=8.2, tfs=9.0)
arrow((106.0, 38.6), (98.0, 28.9))                      # store -> index (chunks)
ax.plot([118.3, 118.3, 102.8], [38.6, 5.6, 5.6], color=EDGE, lw=1.2, zorder=1)   # store -> SQL (tables), routed along the right edge
arrow((103.4, 5.6), (102.4, 5.6))
ax.text(103.4, 33.0, "chunks", fontsize=7.6, color="#555", ha="left"); ax.text(119.0, 22, "tables", fontsize=7.6, color="#555", rotation=90, va="center")
arrow((79.4, 17.0), (83.1, 21.5)); arrow((79.4, 14.5), (83.1, 9.0))
arrow((102.4, 21.5), (104.6, 19.0)); arrow((102.4, 9.5), (104.6, 14.5))
fig.savefig("figures/fig1_architecture.png", bbox_inches="tight", facecolor="white"); print("ok")
