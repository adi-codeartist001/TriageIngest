"""Figures for the B.Tech project report. Numbers come only from facts.json.
usage: python figures_report.py facts.json <paper_fig_dir> <out_dir>"""
import json, sys, subprocess, pathlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

F = json.load(open(sys.argv[1])); PAPER = pathlib.Path(sys.argv[2]); OUT = pathlib.Path(sys.argv[3]); OUT.mkdir(exist_ok=True, parents=True)
plt.rcParams.update({'font.family': 'Liberation Serif', 'font.size': 10, 'pdf.fonttype': 42, 'axes.spines.top': False, 'axes.spines.right': False})
CF, CM, CH = '#9A9A9A', '#E8743B', '#2A6FD6'
num = lambda k: float(F[k].rstrip('%'))

# ---------------- Fig 3.1 architecture ----------------
def arch():
    fig, ax = plt.subplots(figsize=(7.4, 4.95)); ax.set_xlim(0, 100); ax.set_ylim(0, 66.5); ax.axis('off')
    T, B = 8.6, 7.3
    def box(x, y, w, h, title, body='', fc='#FFFFFF', ec='#3B4A63', tsize=T, bsize=B, center=False):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.2,rounding_size=0.9', fc=fc, ec=ec, lw=0.9))
        if center: ax.text(x + w / 2, y + h / 2, title, ha='center', va='center', fontsize=tsize, weight='bold', color='#1F2A44'); return
        ax.text(x + w / 2, y + h - 1.3, title, ha='center', va='top', fontsize=tsize, weight='bold', color='#1F2A44')
        if body: ax.text(x + w / 2, y + h - 4.6, body, ha='center', va='top', fontsize=bsize, color='#333333', linespacing=1.2)
    def arr(x1, y1, x2, y2, color='#4A4A4A', ls='-', rad=0.0):
        ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle='-|>', mutation_scale=9, color=color, lw=0.9, ls=ls,
                                     connectionstyle=f'arc3,rad={rad}', shrinkA=0, shrinkB=0))
    def region(x, y, w, h, label):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.25,rounding_size=1.0', fc='#F6F8FB', ec='#9AA5B8', lw=0.8, ls=(0, (4, 3))))
        ax.text(x + 1.0, y + h - 0.8, label, ha='left', va='top', fontsize=8.8, weight='bold', color='#1F2A44')
    region(0.5, 34, 99, 32, 'A.  Ingestion (every page of every file)')
    box(1.2, 36.5, 15.8, 24, '1. Input files', 'digital PDF\nscanned PDF\nPNG / JPG / TIFF\nCSV / TSV / XLSX\nDOCX / TXT / MD\n\none unit =\none page or sheet', fc='#E8EEF7')
    box(19.3, 36.5, 14.6, 24, '2. Profiler', '11 cheap features\nfrom the text layer\nand object list\n(words, digits,\nlines, images,\ndrawings)\n\nno OCR, ~2 ms', fc='#FFF6DD')
    box(36, 48.5, 16, 12, '3. Router', '4 random forests:\ngain and seconds of\nmedium and heavy', fc='#FBE3E3')
    box(36, 36.5, 16, 9.5, 'Budget planner', 'best gain per second\nfirst, until budget B', fc='#FFFFFF')
    box(55, 54.0, 19, 6.5, 'FAST: text layer', '120-word chunks', fc='#EFEFEF', ec=CF, tsize=8.2, bsize=7.0)
    box(55, 45.3, 19, 6.5, 'MEDIUM: tables', 'PyMuPDF cells kept', fc='#FCE6DA', ec=CM, tsize=8.2, bsize=7.0)
    box(55, 36.5, 19, 6.5, 'HEAVY: OCR + SQL', 'Tesseract, Column=value', fc='#DCE8FA', ec=CH, tsize=8.2, bsize=7.0)
    box(76.5, 36.5, 22, 24, '4. One store', 'chunks of every path\nin one format,\ntagged with file\nand page\n\n+ SQL table store\n+ routing log', fc='#EDE7F6')
    arr(17.0, 48.5, 19.3, 48.5); arr(33.9, 48.5, 36, 48.5); arr(44, 48.5, 44, 46.0)
    for yy in (57.25, 48.55, 39.75):
        arr(52, 41.25, 55, yy); arr(74, yy, 76.5, 48.5)
    ax.text(98.5, 63.4, 'budget  B = β × (heavy time − fast time)', fontsize=7.6, ha='right', color='#7A1F1F', style='italic')
    region(0.5, 0.5, 45, 31, 'B.  Offline calibration (once)')
    box(2, 16.5, 20, 10.5, 'Calibration split', 'disjoint from the\ntest documents', fc='#E8EEF7')
    box(2, 2.5, 20, 10.5, 'Run all three paths', 'on every page;\ntime each path')
    box(24, 2.5, 19.5, 10.5, 'Label each page', 'gain = extra answers\ncost = seconds')
    box(24, 16.5, 19.5, 10.5, 'Fit 4 random forests', 'saved as router.pkl', fc='#FBE3E3')
    arr(12, 16.5, 12, 13); arr(22, 7.75, 24, 7.75); arr(33.75, 13, 33.75, 16.5)
    arr(41, 27.2, 42, 36.3, color='#B03A3A', ls='--')
    ax.text(40.2, 29.4, 'trained router', fontsize=7.2, color='#B03A3A', ha='right', va='center')
    region(48, 0.5, 51.5, 31, 'C.  Question answering')
    box(49.5, 13.5, 12, 6, 'Question', center=True)
    box(64, 16.5, 17.5, 10.5, '5. Retrieval', 'BM25 + TF-IDF +\nentity graph, RRF', fc='#E3EEF9')
    box(64, 2.5, 17.5, 10.5, 'SQL lookup', 'entity + column\n-> table cell', fc='#E3EEF9')
    box(84, 5.5, 14.5, 18.5, '6. LLM answer', 'Groq API,\ntemperature 0,\nonly from the\nretrieved text,\ncached', fc='#FFF6DD')
    arr(61.5, 17.5, 64, 21.75); arr(61.5, 15.5, 64, 7.75); arr(81.5, 21.75, 84, 18); arr(81.5, 7.75, 84, 11)
    arr(84, 36.3, 76, 27.2, color='#555555')
    ax.text(81.8, 32.3, 'reads', fontsize=7.2, color='#555555', ha='left')
    fig.savefig(OUT / 'fig3_1_architecture.png', dpi=300, bbox_inches='tight', pad_inches=0.03); plt.close(fig)

# ---------------- Fig 4.x real data ----------------
def real():
    fig, (a, b) = plt.subplots(1, 2, figsize=(9.6, 4.0), gridspec_kw={'width_ratios': [1.45, 1]})
    pts = [('fast everywhere', 'fast', CF), ('medium everywhere', 'medium', CM), ('heavy everywhere', 'heavy', CH),
           ('document rule', 'docrule', '#555555'), ('page router, 15%', 'page15', '#1B9E77'), ('document router, 15%', 'doc15', '#7570B3'),
           ('random pages, 15%', 'rand15', '#B8860B'), ('page router, 30%', 'page30', '#1B9E77'), ('document router, 30%', 'doc30', '#7570B3'),
           ('random pages, 30%', 'rand30', '#B8860B'), ('oracle, 30%', 'oracle30', '#D62728')]
    ys = list(range(len(pts)))[::-1]
    for y, (lab, k, c) in zip(ys, pts):
        v = num(f'real.{k}.recall'); t = num(f'real.{k}.sec')
        a.barh(y, v - 0.5, left=0.5, color=c, height=0.68)
        a.text(v + 0.003, y, f'{v:.3f}   ({t:g} s)', va='center', fontsize=7.8)
    for yy in (7.5, 3.5): a.axhline(yy, color='#BBBBBB', lw=0.6, ls=':')
    a.set_yticks(ys); a.set_yticklabels([p[0] for p in pts], fontsize=8.2); a.set_xlim(0.5, 0.80)
    a.set_xlabel('answer-evidence recall@5 (time to ingest the 275 test pages in brackets)', fontsize=8.6)
    a.set_title('(a) every setup on the real dev split (139 questions)', fontsize=9.5)
    # panel b
    groups = [('pages with a text layer\n(%s questions)' % F['real.text.q'], [num('real.text.fast.recall'), num('real.text.heavy.recall'), num('real.text.page30.recall')]),
              ('pages without a text layer\n(%s questions)' % F['real.notext.q'],
               [int(F['real.notext.fast.found']) / int(F['real.notext.q']), int(F['real.notext.heavy.found']) / int(F['real.notext.q']), int(F['real.notext.page30.found']) / int(F['real.notext.q'])])]
    w = 0.26
    for gi, (g, vals) in enumerate(groups):
        for j, (v, c, lab) in enumerate(zip(vals, [CF, CH, '#1B9E77'], ['fast', 'heavy', 'page router 30%'])):
            b.bar(gi + (j - 1) * w, v, w, color=c, label=lab if gi == 0 else None)
            b.text(gi + (j - 1) * w, v + 0.015, f'{v:.2f}', ha='center', fontsize=7.8)
    b.set_xticks([0, 1]); b.set_xticklabels([g for g, _ in groups], fontsize=8.2); b.set_ylim(0, 0.85); b.set_ylabel('recall@5')
    b.legend(fontsize=7.8, frameon=False, loc='upper right'); b.set_title('(b) where heavy extraction helps', fontsize=9.5)
    fig.tight_layout(); fig.savefig(OUT / 'fig4_real.png', dpi=220, bbox_inches='tight'); plt.close(fig)

# ---------------- Fig 4.x improvement switches: development vs held-out (forest plot) ----------------
def improve():
    import re
    def parse(k):
        if k not in F: return None
        v = [float(x) for x in re.findall(r'[-+]?\d+\.?\d*', F[k])]; return v[0], v[1], v[2]
    rows = [('1  guard on rebuilt tables', 'router 30%', 'guard', 'page30'),
            ('2  text-overlap router labels', 'router 15%', 'text', 'page15'),
            ('2  text-overlap router labels', 'router 30%', 'text', 'page30'),
            ('3  heading + title prefixes', 'heavy', 'hd', 'heavy'),
            ('3  heading + title prefixes', 'router 30%', 'hd', 'page30'),
            ('3  table captions', 'router 30%', 'cap', 'page30'),
            ('3b dense embeddings (MiniLM)', 'router 30%', 'emb', 'page30'),
            ('4  OCR psm 3', 'heavy', 'psm3', 'heavy'),
            ('4  OCR psm 3', 'router 30%', 'psm3', 'page30'),
            ('5  LLM text-to-SQL', 'heavy', 'sql', 'heavy')]
    fig, ax = plt.subplots(figsize=(7.6, 3.35)); n = len(rows)
    for i, (lab, setup, ab, sk) in enumerate(rows):
        y = n - 1 - i
        for dy, split, mk, name in ((0.17, 'dev', 'o', 'development'), (-0.17, 'pool', 's', 'held-out (pooled)')):
            v = parse(f'abl.{ab}.{split}.{sk}')
            if v is None:
                ax.text(0.3, y + dy, 'not run' if split == 'pool' else 'development: retrieval metrics only', va='center', fontsize=7.8, color='#888888', style='italic'); continue
            d, lo, hi = v; sg = lo > 0 or hi < 0
            c = '#C0392B' if sg else ('#2A6FD6' if split == 'pool' else '#8A8A8A')
            ax.plot([lo, hi], [y + dy, y + dy], color=c, lw=2.0); ax.plot(d, y + dy, mk, color=c, ms=5, mfc=c if split == 'pool' else 'white', mew=1.3)
    ax.axvline(0, color='black', lw=0.8)
    for yy in (n - 1.5, n - 3.5, n - 6.5, n - 7.5, n - 9.5): ax.axhline(yy, color='#DDDDDD', lw=0.6)
    ax.set_yticks(range(n)); ax.set_yticklabels([f'{r[0]}   ({r[1]})' for r in rows][::-1], fontsize=8.2)
    ax.set_xlim(-10, 17); ax.set_ylim(-0.6, n - 0.4); ax.tick_params(axis='x', labelsize=8.4)
    ax.set_xlabel('change of end-to-end recall@5 (percentage points, 95% document-bootstrap interval)', fontsize=8.6)
    from matplotlib.lines import Line2D
    ax.legend(handles=[Line2D([], [], color='#8A8A8A', marker='o', mfc='white', lw=2, label='development (139 q)'),
                       Line2D([], [], color='#2A6FD6', marker='s', lw=2, label='held-out, pooled (%s q)' % F['ho.test.q']),
                       Line2D([], [], color='#C0392B', lw=2, label='interval excludes zero')], fontsize=8.0, frameon=False, loc='lower left', bbox_to_anchor=(-0.02, 1.0), ncol=3)
    ax.grid(axis='x', alpha=0.25); fig.tight_layout(); fig.savefig(OUT / 'fig4_improve.png', dpi=220, bbox_inches='tight'); plt.close(fig)

def paper_figs():
    for n in ('survival_by_type', 'frontier', 'scanned_tables', 'case_study', 'equal_budget', 'routing_by_type', 'page_mix'):
        subprocess.run(['pdftoppm', '-png', '-r', '300', '-singlefile', str(PAPER / f'{n}.pdf'), str(OUT / f'paper_{n}')], check=True)

ONLY = sys.argv[4:]   # optional: names of the figure functions to rebuild, e.g. improve
for f in (ONLY or ['arch', 'real', 'improve', 'paper_figs']): globals()[f]()
print('figures ->', OUT)
