"""Edit the teammate's deck in place: same shapes, fonts and colours; new text from facts.json; two new slides already duplicated."""
import re, json, shutil, os
from PIL import Image
U = "/tmp/ppt_in/un/ppt/"; F = json.load(open("/sessions/happy-vigilant-pasteur/work/paper/facts.json"))
r3 = lambda x: f"{x:.3f}"; n1 = lambda x: f"{x:.1f}"; p1 = lambda x: f"{100 * x:.1f}%"; p0 = lambda x: f"{100 * x:.0f}%"
esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

def load(n): return open(U + f"slides/slide{n}.xml", encoding="utf-8").read()
def save(n, s): open(U + f"slides/slide{n}.xml", "w", encoding="utf-8").write(s)
def shapes(s): return [m for m in re.finditer(r'<p:(sp|pic|graphicFrame)>.*?</p:\1>', s, re.S)]
def get(s, name):
    for m in shapes(s):
        if re.search(rf'name="{re.escape(name)}"', m.group(0)): return m
    raise KeyError(name)
def replace_shape(s, name, fn):
    m = get(s, name); return s[:m.start()] + fn(m.group(0)) + s[m.end():]
def delete_shape(s, name):
    m = get(s, name); return s[:m.start()] + s[m.end():]

def set_paras(block, items, ppr_edit=None):
    """items: str or (label, rest). Paragraph template = first paragraph; label run = bold run if the template has one."""
    paras = re.findall(r'<a:p>.*?</a:p>', block, re.S); tpl = paras[0]
    ppr = re.search(r'<a:pPr.*?</a:pPr>|<a:pPr[^>]*/>', tpl, re.S); ppr = ppr.group(0) if ppr else ""
    runs = re.findall(r'<a:r>.*?</a:r>', tpl, re.S); rprs = [re.search(r'<a:rPr.*?</a:rPr>', r, re.S).group(0) for r in runs]
    end = re.search(r'<a:endParaRPr.*?</a:endParaRPr>|<a:endParaRPr[^>]*/>', tpl, re.S); end = end.group(0) if end else ""
    bold = next((x for x in rprs if 'b="1"' in x), rprs[0]); plain = next((x for x in rprs if 'b="1"' not in x), rprs[0].replace(' b="1"', ""))
    out = []
    for i, it in enumerate(items):
        pp = ppr_edit(ppr, i) if ppr_edit else ppr
        if isinstance(it, tuple):
            rr = f'<a:r>{bold}<a:t>{esc(it[0])}</a:t></a:r><a:r>{plain}<a:t xml:space="preserve"> {esc(it[1])}</a:t></a:r>'
        else:
            rr = f'<a:r>{rprs[0]}<a:t>{esc(it)}</a:t></a:r>'
        out.append(f'<a:p>{pp}{rr}{end}</a:p>')
    first = block.index(paras[0]); last = block.index(paras[-1]) + len(paras[-1])
    return block[:first] + "".join(out) + block[last:]
def text(s, name, *items, **kw): return replace_shape(s, name, lambda b: set_paras(b, list(items), **kw))
def set_xywh(block, x=None, y=None, w=None, h=None):
    m = re.search(r'<a:off x="(\d+)" y="(\d+)"/>\s*<a:ext cx="(\d+)" cy="(\d+)"/>', block); ox, oy, cw, ch = map(int, m.groups())
    nx, ny, nw, nh = x if x is not None else ox, y if y is not None else oy, w if w is not None else cw, h if h is not None else ch
    return block[:m.start()] + f'<a:off x="{nx}" y="{ny}"/><a:ext cx="{nw}" cy="{nh}"/>' + block[m.end():]
def fit_pic(block, png):
    """letterbox the picture inside its own box with srcRect padding, preserving the image aspect ratio"""
    m = re.search(r'<a:ext cx="(\d+)" cy="(\d+)"/>', block); bw, bh = map(int, m.groups()); iw, ih = Image.open(png).size
    ar_i, ar_b = iw / ih, bw / bh
    if ar_i > ar_b: pad = (ar_i / ar_b - 1) / 2; rect = f'<a:srcRect l="0" r="0" t="{-int(pad * 100000)}" b="{-int(pad * 100000)}"/>'
    else: pad = (ar_b / ar_i - 1) / 2; rect = f'<a:srcRect l="{-int(pad * 100000)}" r="{-int(pad * 100000)}" t="0" b="0"/>'
    return re.sub(r'<a:srcRect[^>]*/>', rect, block)
def set_media(n, rid, png, newname):
    shutil.copy(png, U + "media/" + newname); rel = U + f"slides/_rels/slide{n}.xml.rels"; r = open(rel).read()
    r = re.sub(rf'(Id="{rid}"[^>]*Target=")[^"]*(")', rf'\g<1>../media/{newname}\g<2>', r)
    if f'Target="../media/{newname}"' not in r: r = re.sub(rf'(Target=")[^"]*("[^>]*Id="{rid}")', rf'\g<1>../media/{newname}\g<2>', r)
    assert f"../media/{newname}" in r, (n, rid); open(rel, "w").write(r)
FIG = "/tmp/ppt_in/fig/"

# ---------------- slide 1: title
s = load(1)
s = text(s, "Text 2", "Efficient Heterogeneous Data Ingestion for Retrieval-Augmented Generation")
s = text(s, "Text 3", "Aditya Jain · Aditya Srivastava · Aekta Goley · Aastha Yadav", "Faculty Mentors: Dr. Ruby Panwar · Chhavi Bajpai",
         "Department of Computer Engineering and Applications, GLA University, Mathura")
save(1, s)

# ---------------- slide 2: agenda (fix numbering: explicit startAt per item; 8 items)
s = load(2)
items = ["About the Project", "Literature Review", "Research Gaps", "Proposed Methodology", "Work Done So Far", "Work in Progress", "Results", "Conclusion"]
def num(ppr, i): return re.sub(r'startAt="\d+"', f'startAt="{i + 1}"', ppr).replace('<a:spcPts val="4900"/>', '<a:spcPts val="4150"/>')
s = replace_shape(s, "Text 2", lambda b: set_paras(b, items, ppr_edit=num).replace('sz="2800"', 'sz="2600"'))
save(2, s)

# ---------------- slide 3: about the project
s = load(3)
s = text(s, "Text 4", ("Problem:", "RAG can only retrieve what ingestion extracts, so evidence lost at extraction is lost for good"),
         ("Challenge:", f"on about 400 mixed pages the text layer takes {n1(F['fast_sec'])} s but loses {p1(1 - F['fast_recall'])} of the evidence; OCR on every page takes {n1(F['heavy_sec'])} s"),
         ("Approach:", "TriageIngest routes each page to the cheapest path that still recovers its evidence, under a user-set budget"))
s = text(s, "Text 7", ("Inputs:", "digital and scanned PDFs, charts, CSV files"), ("Core:", "page profiler, learned random-forest router and three extraction paths"),
         ("Retrieval:", "BM25, TF-IDF and entity graph, plus a SQL table store"), ("Evaluation:", f"synthetic corpus, 4 test splits, {F['n_test_pages']:,} pages, {F['n_test_q']:,} questions"),
         ("Out of scope:", "LLM answer generation, real-world corpora"))
save(3, s)

# ---------------- slide 5: literature review 2 (fix HERB and OHRBench; drop the footnote that overlapped the table)
s = load(5)
s = s.replace("<a:t>Synthetic enterprise benchmark with 41 query templates</a:t>", "<a:t>Synthetic enterprise benchmark; multi-hop questions over 39,190 artifacts</a:t>")
s = s.replace("<a:t>Zhang et al., OHRBench, arXiv 2024</a:t>", "<a:t>Zhang et al., OHRBench, ICCV 2025</a:t>")
s = delete_shape(s, "Text 2"); save(5, s)

# ---------------- slide 11 (new, from slide 7 layout): research gaps
s = load(11)
s = text(s, "Text 0", "3 · RESEARCH GAPS"); s = text(s, "Text 1", "What Existing Work Leaves Open")
gaps = [("Ingestion is assumed to be solved", "Most systems start from already-extracted text [1, 3, 4, 6], although OCR noise is known to hurt RAG [7]"),
        ("No page-level, budget-aware extraction", "One parser is used for every page [5, 7]; adaptive routing exists only per question (Adaptive-RAG)"),
        ("Cost is not reported with accuracy", "Benchmarks report accuracy only [2, 6, 7]; cost-benefit has been studied only for chunking [8]"),
        ("Table structure is lost", "Flattening tables breaks the value–row–column link [3]; chunks cannot answer totals or counts"),
        ("Heavy orchestration", "Multi-agent and multi-store systems add costly language-model calls at query time [4, 5]")]
for k, (hd, ds) in enumerate(gaps):
    s = replace_shape(s, f"Text {4 + 4 * k}", lambda b, hd=hd: set_xywh(set_paras(b, [hd]), w=9700000))
    s = replace_shape(s, f"Text {5 + 4 * k}", lambda b, ds=ds: set_xywh(set_paras(b, [ds]), w=9730740))
    s = text(s, f"Text {3 + 4 * k}", f"G{k + 1}")
s = s.replace('<a:t>G1</a:t>', '<a:t>G1</a:t>')  # numbers become G1..G5
save(11, s)

# ---------------- slide 6: methodology (new diagram that matches the code)
s = load(6)
s = text(s, "Text 0", "4 · PROPOSED METHODOLOGY")
s = text(s, "Text 5", f"Run all three paths on 290 calibration pages; train random-forest gain and cost predictors.")
s = text(s, "Text 7", f"Profile each page (11 features, {n1(F['prof_ms_per_page'])}\u00a0ms), predict gain and cost, plan paths under budget B, extract.")
s = text(s, "Text 9", "BM25, TF-IDF and entity graph fused by RRF, plus a SQL table store for exact and aggregate answers.")
set_media(6, "rId1", FIG + "fig1_architecture.png", "fig1_architecture.png")
s = replace_shape(s, "Image 0", lambda b: fit_pic(b, FIG + "fig1_architecture.png")); save(6, s)

# ---------------- slide 7: work done so far
s = load(7)
s = text(s, "Text 0", "5 · WORK DONE SO FAR")
done = [("Synthetic corpus", f"Seeded generator, 7 page kinds, needle questions: 290 calibration pages and 4 test splits ({F['n_test_pages']:,} pages)"),
        ("Profiler and extraction paths", f"11 cheap features (about {n1(F['prof_ms_per_page'])}\u00a0ms per page); fast, medium and heavy (OCR and table recovery) paths"),
        ("Learned router", "Random forests predict gain and cost; a greedy planner spends the budget where gain per second is highest"),
        ("Hybrid index and SQL store", "BM25, TF-IDF and entity graph fused by RRF; recovered tables loaded into SQLite"),
        ("Evaluation and research paper", "Full re-run on 4 test splits; RF vs gradient boosting vs ridge; PyMuPDF4LLM baseline; paper written")]
for k, (hd, ds) in enumerate(done):
    s = replace_shape(s, f"Text {4 + 4 * k}", lambda b, hd=hd: set_xywh(set_paras(b, [hd]), w=9700000))
    s = replace_shape(s, f"Text {5 + 4 * k}", lambda b, ds=ds: set_xywh(set_paras(b, [ds]), w=9730740))
save(7, s)

# ---------------- slide 8: work in progress
s = load(8)
s = text(s, "Text 0", "6 · WORK IN PROGRESS")
s = text(s, "Text 4", "Test on real public PDFs with tables and scans", "Add LLM answer generation (EM/F1, faithfulness)", "Table and OCR quality metrics (TEDS, CER)")
s = text(s, "Text 7", f"Improve scanned tables ({p0(F['kind_scan_table']['heavy'])} recall today)", "Fix missed digital tables in the new PyMuPDF", "Deskew step for rotated scans",
         "Vision model for charts; neural embeddings")
save(8, s)

# ---------------- slides 9 and 12: results
def results(n, label, title, left, right, stats, frame_h):
    s = load(n); s = text(s, "Text 0", label); s = text(s, "Text 1", title)
    W_, X1, X2, Y = 5180000, 812800, 6192850, 1584325
    for frame, inner, pic, x, png, rid, nm in (("Shape 2", "Shape 3", "Image 0", X1, left, "rId1", None), ("Shape 4", "Shape 5", "Image 1", X2, right, "rId2", None)):
        s = replace_shape(s, frame, lambda b, x=x: set_xywh(b, x=x, y=Y, w=W_, h=frame_h))
        s = replace_shape(s, inner, lambda b, x=x: set_xywh(b, x=x + 6350, y=Y + 6350, w=W_ - 12700, h=frame_h - 12700))
        s = replace_shape(s, pic, lambda b, x=x, png=png: fit_pic(set_xywh(b, x=x + 12700, y=Y + 12700, w=W_ - 25400, h=frame_h - 25400), png))
        set_media(n, rid, png, f"s{n}_{os.path.basename(png)}")
    sy = Y + frame_h + 274320
    for k, (val, cap) in enumerate(stats):
        cx = [819150, 4408964, 7998857][k]
        s = replace_shape(s, f"Shape {6 + 3 * k}", lambda b: set_xywh(b, y=sy))
        s = replace_shape(s, f"Text {7 + 3 * k}", lambda b, val=val: set_xywh(set_paras(b, [val]), y=sy + 100334))
        s = replace_shape(s, f"Text {8 + 3 * k}", lambda b, cap=cap: set_xywh(set_paras(b, [cap]), y=sy + 588014))
    save(n, s)
results(9, "7 · RESULTS (1 OF 2)", "Accuracy Against Cost", FIG + "frontier.png", FIG + "by_kind.png",
        [(r3(F["page_rf_30_recall"]), f"recall at {p1(F['page_rf_30_costfrac'])} of the heavy cost ({p1(F['rf30_share_of_heavy_recall'])} of full recall)"),
         (f"+{n1(F['vs_random_range'][0])} to {n1(F['vs_random_range'][1])}", "points over random page selection at equal budget"),
         (f"{n1(F['heavy_vs_p4_pts'])} pts", f"more evidence than PyMuPDF4LLM at {p1(F['heavy_vs_p4_cost_saving'])} lower cost")], 2878000)
results(12, "7 · RESULTS (2 OF 2)", "Comparative Study", FIG + "equal_budget.png", FIG + "models.png",
        [(f"{n1(F['eq_model_maxdiff_pts'])} pts", "largest recall gap between RF, gradient boosting and ridge at equal cost"),
         (r3(F["diag_rf_heavy"]["spearman"]), f"cost-ranking accuracy of random forest (ridge {r3(F['diag_ridge_heavy']['spearman'])})"),
         (p0(F["agg_sql"]), f"aggregate questions answered by the SQL store vs {p1(F['agg_rag'])} for chunks")], 2878000)

# ---------------- slide 10: conclusion
s = load(10)
s = text(s, "Text 0", "8 · CONCLUSION")
s = text(s, "Text 2", f"Page-level routing turns cost into a dial: {r3(F['page_rf_30_recall'])} recall at {p1(F['page_rf_30_costfrac'])} of the heavy cost and {r3(F['page_rf_70_recall'])} at {p1(F['page_rf_70_costfrac'])}",
         f"It beats random page selection by {n1(F['vs_random_range'][0])}–{n1(F['vs_random_range'][1])} points and document-level routing by {n1(F['vs_doc_range'][0])}–{n1(F['vs_doc_range'][1])} points at equal budget",
         f"The heavy path beats PyMuPDF4LLM by {n1(F['heavy_vs_p4_pts'])} points at {p1(F['heavy_vs_p4_cost_saving'])} lower cost; the SQL store answers {p0(F['agg_sql'])} of aggregate questions")
s = text(s, "Text 3", f"Limits: synthetic corpus, evidence recall rather than LLM answers, CPU-only timings; scanned tables remain weakest ({p1(F['kind_scan_table']['heavy'])}).")
save(10, s)
# section labels on slides 4 and 5 are already "2 · LITERATURE REVIEW"; slide 3 label stays "1 · ..."

s = load(12)
s = s.replace('descr="Cost–recall frontier for page-level routing, document-level routing and baselines"', 'descr="Recall difference of the page-level router against random pages, document-level routing and the oracle at equal budget"')
s = s.replace('descr="Recall by page type for fast, medium and heavy extraction paths"', 'descr="Prediction quality of random forest, gradient boosting and ridge routers"')
save(12, s)
print("edited")
