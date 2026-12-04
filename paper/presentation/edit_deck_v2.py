"""v2 restructure of the TriageIngest deck to the college brief:
Cover, TOC, About, Literature review (comparative + gaps), Methodology (step-by-step diagram),
Work done (~70%, with gap mapping), Work in progress (~30%), Results, Conclusion, Thank you.
Run after add_slide.py has created slide13 (copy of gaps slide11) and slide14 (copy of cover slide1).
All numbers come from paper/facts.json."""
import re, json, sys

U = sys.argv[1].rstrip("/") + "/ppt/"
F = json.load(open(sys.argv[2]))
r3 = lambda x: f"{x:.3f}"; n1 = lambda x: f"{x:.1f}"; p1 = lambda x: f"{100 * x:.1f}%"; p0 = lambda x: f"{100 * x:.0f}%"
esc = lambda t: t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

INK, TEAL, CREAM, LINE, MUTED, NAVY = "12202F", "0B6E70", "F4F1EA", "D9D3C4", "56606B", "12202F"
HEAD, BODY = "Space Grotesk", "Inter"
LABEL_Y, TITLE_Y = 609600, 959486          # one position for every content-slide label and title
X0, W = 819150, 10553700; XR = X0 + W       # content frame used by the existing cards

def load(n): return open(U + f"slides/slide{n}.xml", encoding="utf-8").read()
def save(n, s): open(U + f"slides/slide{n}.xml", "w", encoding="utf-8").write(s)
def shapes(s): return list(re.finditer(r'<p:(sp|pic|graphicFrame|cxnSp)>.*?</p:\1>', s, re.S))
def get(s, name):
    for m in shapes(s):
        if re.search(rf'name="{re.escape(name)}"', m.group(0)): return m
    raise KeyError(name)
def replace_shape(s, name, fn):
    m = get(s, name); return s[:m.start()] + fn(m.group(0)) + s[m.end():]
def delete_shape(s, name):
    m = get(s, name); return s[:m.start()] + s[m.end():]
def xywh(block):
    m = re.search(r'<a:off x="(\d+)" y="(\d+)"/>\s*<a:ext cx="(\d+)" cy="(\d+)"/>', block); return list(map(int, m.groups()))
def set_xywh(block, x=None, y=None, w=None, h=None):
    m = re.search(r'<a:off x="(\d+)" y="(\d+)"/>\s*<a:ext cx="(\d+)" cy="(\d+)"/>', block); ox, oy, cw, ch = map(int, m.groups())
    v = [ox if x is None else x, oy if y is None else y, cw if w is None else w, ch if h is None else h]
    return block[:m.start()] + f'<a:off x="{v[0]}" y="{v[1]}"/><a:ext cx="{v[2]}" cy="{v[3]}"/>' + block[m.end():]

def set_paras(block, items, ppr_edit=None):
    """Same paragraph/run formatting as the shape's first paragraph. items: str or (bold label, rest)."""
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

def normalise_header(s, dy_rest=True):
    """Put label and title at the standard position and move everything else by the same amount as the title."""
    ty = xywh(get(s, "Text 1").group(0))[1]; d = TITLE_Y - ty
    s = replace_shape(s, "Text 0", lambda b: set_xywh(b, y=LABEL_Y)); s = replace_shape(s, "Text 1", lambda b: set_xywh(b, y=TITLE_Y))
    if dy_rest and d:
        for m in reversed(shapes(s)):
            b = m.group(0); nm = re.search(r'name="([^"]*)"', b).group(1)
            if nm in ("Text 0", "Text 1"): continue
            x, y, w, h = xywh(b); s = s[:m.start()] + set_xywh(b, y=y + d) + s[m.end():]
    return s

# ---------- new-shape XML (same fonts and colours as the deck) ----------
class Ids:
    def __init__(self, s): self.n = max(int(i) for i in re.findall(r'<p:cNvPr id="(\d+)"', s))
    def __call__(self): self.n += 1; return self.n
def run(t, sz, color=INK, b=False, font=BODY):
    return (f'<a:r><a:rPr lang="en-US" sz="{int(sz * 100)}" b="{1 if b else 0}" dirty="0"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
            f'<a:latin typeface="{font}" pitchFamily="34" charset="0"/><a:ea typeface="{font}" pitchFamily="34" charset="-122"/>'
            f'<a:cs typeface="{font}" pitchFamily="34" charset="-120"/></a:rPr><a:t xml:space="preserve">{esc(t)}</a:t></a:r>')
def para(runs, algn="l", ln=None, after=0, spc=None):
    lnx = f'<a:lnSpc><a:spcPct val="{int(ln * 1000)}"/></a:lnSpc>' if ln else ""
    return f'<a:p><a:pPr algn="{algn}" marL="0" indent="0">{lnx}<a:spcBef><a:spcPts val="0"/></a:spcBef><a:spcAft><a:spcPts val="{int(after * 100)}"/></a:spcAft><a:buNone/></a:pPr>{"".join(runs)}</a:p>'
def box(ids, name, x, y, w, h, paras="", fill=None, line=None, geom="rect", adj=None, dash=None, anchor="t", ins=(0, 0, 0, 0), lw=12700, txbox=False):
    av = f'<a:gd name="adj" fmla="val {adj}"/>' if adj is not None else ""
    fx = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else "<a:noFill/>"
    lx = (f'<a:ln w="{lw}"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill><a:prstDash val="{dash or "solid"}"/></a:ln>' if line else "<a:ln><a:noFill/></a:ln>")
    body = (f'<p:txBody><a:bodyPr wrap="square" lIns="{ins[0]}" tIns="{ins[1]}" rIns="{ins[2]}" bIns="{ins[3]}" rtlCol="0" anchor="{anchor}"><a:noAutofit/></a:bodyPr>'
            f'<a:lstStyle/>{paras or para([run("", 10)])}</p:txBody>')
    tb = ' txBox="1"' if txbox else ""
    return (f'<p:sp><p:nvSpPr><p:cNvPr id="{ids()}" name="{name}"/><p:cNvSpPr{tb}/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
            f'<a:prstGeom prst="{geom}"><a:avLst>{av}</a:avLst></a:prstGeom>{fx}{lx}</p:spPr>{body}</p:sp>')
def tbox(ids, name, x, y, w, h, paras, anchor="t"): return box(ids, name, x, y, w, h, paras, anchor=anchor, txbox=True)
def arrow(ids, name, x1, y1, x2, y2, color=TEAL, lw=22225):
    """straight arrow from (x1,y1) to (x2,y2); arrowhead at (x2,y2). Uses headEnd when the end point is the box origin."""
    x, y, w, h = min(x1, x2), min(y1, y2), abs(x2 - x1), abs(y2 - y1)
    at_origin = (x2, y2) == (x, y)
    tri = '<a:{} type="triangle" w="med" len="med"/>'.format("headEnd" if at_origin else "tailEnd")
    return (f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{ids()}" name="{name}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr><p:spPr><a:xfrm><a:off x="{x}" y="{y}"/>'
            f'<a:ext cx="{w}" cy="{h}"/></a:xfrm><a:prstGeom prst="straightConnector1"><a:avLst/></a:prstGeom>'
            f'<a:ln w="{lw}"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill>{tri}</a:ln></p:spPr></p:cxnSp>')
def badge(ids, name, x, y, d, label, fill=TEAL, color="FFFFFF", sz=14):
    return box(ids, name, x, y, d, d, para([run(label, sz, color, True, HEAD)], "ctr"), fill=fill, geom="ellipse", anchor="ctr")
def add(s, xml): i = s.index("</p:spTree>"); return s[:i] + xml + s[i:]

# =============== slide 2: table of contents (7 sections, Thank You closes the deck)
s = normalise_header(load(2))
toc = ["About the Project", "Literature Review and Research Gaps", "Proposed Methodology", "Work Done (about 70% complete)",
       "Work in Progress (remaining 30%)", "Results", "Conclusion"]
def num(ppr, i): return re.sub(r'startAt="\d+"', f'startAt="{i + 1}"', ppr).replace('<a:spcPts val="4150"/>', '<a:spcPts val="4800"/>')
s = replace_shape(s, "Text 2", lambda b: set_paras(b, toc, ppr_edit=num))
save(2, s)

# =============== slide 3: about the project (position only)
save(3, normalise_header(load(3)))

# =============== slides 4, 5, 11: literature review 1-3 of 3
for n, k in ((4, 1), (5, 2)):
    s = normalise_header(load(n)); s = text(s, "Text 0", f"2 · LITERATURE REVIEW ({k} OF 3)"); s = text(s, "Text 1", "Comparative Study of Existing Work"); save(n, s)
s = normalise_header(load(11)); s = text(s, "Text 0", "2 · LITERATURE REVIEW (3 OF 3): RESEARCH GAPS"); s = text(s, "Text 1", "Gaps We Found in Existing Work"); save(11, s)

# =============== slide 6: proposed methodology, native step-by-step diagram
s = load(6)
for nm in ("Shape 2", "Image 0", "Shape 3", "Text 4", "Text 5", "Text 6", "Text 7", "Text 8", "Text 9"): s = delete_shape(s, nm)
s = normalise_header(s, dy_rest=False)
s = text(s, "Text 0", "3 · PROPOSED METHODOLOGY"); s = text(s, "Text 1", "Step-by-Step Procedure")
rel = U + "slides/_rels/slide6.xml.rels"; r = open(rel).read()
r = re.sub(r'<Relationship Id="rId1"[^>]*fig1_architecture\.png"/>', "", r); open(rel, "w").write(r)
ids = Ids(s); X = []
G = 274320; CW = (W - 4 * G) // 5; cx = lambda i: X0 + i * (CW + G)
Y1, H1 = 1830000, 2120000; Y2 = Y1 + H1 + 400000; H2 = 1880000
lab = lambda t: para([run(t, 10.5, TEAL, True)], spc=150)
X.append(tbox(ids, "Lane online", X0, Y1 - 270000, 7000000, 230000, lab("ONLINE INGESTION · EVERY PAGE OF EVERY DOCUMENT")))
steps = [("Input and split", "Digital PDFs, scanned pages, charts and CSV files are split into pages; each page is routed on its own"),
         ("Profile each page", f"11 cheap features (words, lines, digit ratio, images, drawings, text layer) in {n1(F['prof_ms_per_page'])} ms, no OCR"),
         ("Predict gain and cost", "Random forests estimate the extra evidence (gain) and the seconds (cost) of each upgrade"),
         ("Plan under budget B", "A greedy planner upgrades the page with the most gain per second until B is spent"),
         ("Extract each page", None)]
PAD = 118872
for i, (hd, ds) in enumerate(steps):
    x = cx(i)
    X.append(box(ids, f"Step {i + 1} card", x, Y1, CW, H1, fill="FFFFFF", line=LINE, geom="roundRect", adj=6000))
    X.append(badge(ids, f"Step {i + 1} badge", x + PAD, Y1 + PAD, 384048, str(i + 1)))
    X.append(tbox(ids, f"Step {i + 1} title", x + PAD + 384048 + 91440, Y1 + PAD - 20000, CW - 2 * PAD - 384048 - 91440, 430000,
                  para([run(hd, 13.5, INK, True, HEAD)], ln=92), anchor="ctr"))
    if ds:
        X.append(tbox(ids, f"Step {i + 1} text", x + PAD, Y1 + 640000, CW - 2 * PAD, H1 - 640000 - PAD, para([run(ds, 12, INK)], ln=105)))
    if i < 4:
        X.append(arrow(ids, f"Arrow {i + 1}-{i + 2}", x + CW + 45720, Y1 + H1 // 2, x + CW + G - 45720, Y1 + H1 // 2))
# budget pill inside step 4
X.append(box(ids, "Budget pill", cx(3) + PAD, Y1 + H1 - PAD - 380000, CW - 2 * PAD, 380000,
             para([run("B = 15–70%", 10.5, TEAL, True)], "ctr", ln=95) + para([run("of the heavy cost", 10.5, TEAL, True)], "ctr", ln=95), fill="E3EFEE", geom="roundRect", adj=50000, anchor="ctr"))
# three paths inside step 5
paths = [("FAST", "text layer only", "EAF2F1", INK), ("MEDIUM", "+ table detection", "CFE4E2", INK),
         ("HEAVY", "+ OCR, tables as rows", TEAL, "FFFFFF")]
py0, ph, pg = Y1 + 640000, 400000, 64008
for k, (nm, ds, fl, col) in enumerate(paths):
    X.append(box(ids, f"Path {nm}", cx(4) + PAD, py0 + k * (ph + pg), CW - 2 * PAD, ph,
                 para([run(nm, 10.5, col, True, HEAD)], ln=90) + para([run(ds, 10.5, col)], ln=90), fill=fl, geom="roundRect", adj=14000, anchor="ctr",
                 ins=(73152, 18288, 54864, 18288)))
# offline calibration lane (left, under steps 1-3)
OW = 3 * CW + 2 * G
X.append(box(ids, "Offline panel", X0, Y2, OW, H2, fill="ECE7DC", line="B9AF9A", geom="roundRect", adj=5000, dash="dash"))
X.append(tbox(ids, "Lane offline", X0 + 137160, Y2 + 110000, OW - 274320, 230000, lab("OFFLINE CALIBRATION · RUN ONCE BEFORE INGESTION")))
cal = [("a", "Calibration set", "290 pages and 682 questions, never used for testing"),
       ("b", "Run all paths", "fast, medium and heavy on every page, each one timed"),
       ("c", "Label each page", "gain = extra answers found; cost = seconds taken"),
       ("d", "Train the router", "4 random forests: gain and cost of medium and heavy")]
gm = 182880; mw = (OW - 2 * 137160 - 3 * gm) // 4; my = Y2 + 420000; mh = H2 - 420000 - 137160
for k, (lt, hd, ds) in enumerate(cal):
    x = X0 + 137160 + k * (mw + gm)
    X.append(box(ids, f"Calib {lt}", x, my, mw, mh,
                 para([run(f"{lt}. ", 12, TEAL, True, HEAD), run(hd, 12, INK, True, HEAD)], ln=95, after=4) + para([run(ds, 11, INK)], ln=105),
                 fill="FFFFFF", line=LINE, geom="roundRect", adj=7000, ins=(82296, 82296, 73152, 64008)))
    if k < 3: X.append(arrow(ids, f"Calib arrow {k}", x + mw + 27432, my + mh // 2, x + mw + gm - 27432, my + mh // 2, lw=19050))
# trained router feeds step 3
ax = cx(2) + CW // 2 + 400000
X.append(arrow(ids, "Router arrow", ax, Y2, ax, Y1 + H1, color="B0413E", lw=25400))
X.append(tbox(ids, "Router label", ax + 80000, Y1 + H1 + 90000, 1400000, 220000, para([run("trained router", 10.5, "B0413E", True)])))
# steps 6 and 7 under steps 5 and 4 (U-shaped flow)
fin = [(5, 4, "Index and store", "Chunks are indexed by BM25, TF\u2011IDF and an entity graph, fused by RRF; tables go into SQLite.", "FFFFFF", INK),
       (6, 3, "Answer a question", "Return the top-5 chunks, or an exact value, sum, max or count from SQL, as evidence for the LLM.", NAVY, CREAM)]
for i, col_i, hd, ds, fl, tc in fin:
    x = cx(col_i)
    X.append(box(ids, f"Step {i + 1} card", x, Y2, CW, H2, fill=fl, line=None if fl == NAVY else LINE, geom="roundRect", adj=6000))
    X.append(badge(ids, f"Step {i + 1} badge", x + PAD, Y2 + PAD, 384048, str(i + 1), fill=TEAL if fl != NAVY else "E8A33D", color="FFFFFF" if fl != NAVY else NAVY))
    X.append(tbox(ids, f"Step {i + 1} title", x + PAD + 384048 + 91440, Y2 + PAD - 20000, CW - 2 * PAD - 384048 - 91440, 430000,
                  para([run(hd, 13.5, tc, True, HEAD)], ln=92), anchor="ctr"))
    X.append(tbox(ids, f"Step {i + 1} text", x + PAD, Y2 + 640000, CW - 2 * PAD, H2 - 640000 - PAD, para([run(ds, 12, tc)], ln=105)))
X.append(arrow(ids, "Arrow 5-6", cx(4) + CW // 2, Y1 + H1 + 45720, cx(4) + CW // 2, Y2 - 45720))
X.append(tbox(ids, "Arrow 5-6 label", cx(4) + CW // 2 + 80000, Y1 + H1 + 90000, 1300000, 220000, para([run("chunks + tables", 10.5, TEAL, True)])))
X.append(arrow(ids, "Arrow 6-7", cx(4) - 45720, Y2 + H2 // 2, cx(3) + CW + 45720, Y2 + H2 // 2))
s = add(s, "".join(X)); save(6, s)

# =============== slide 7: work done 1 of 2, steps with the gap each one fills
s = normalise_header(load(7))
s = text(s, "Text 0", "4 · WORK DONE (ABOUT 70% COMPLETE) · 1 OF 2"); s = text(s, "Text 1", "What We Have Built So Far")
done = [("Synthetic corpus with known answers", f"7 page kinds with needle questions; 290 calibration and {F['n_test_pages']:,} test pages", "G1 · G3"),
        ("Page profiler and three extraction paths", f"11 cheap features in {n1(F['prof_ms_per_page'])} ms per page; fast, medium and heavy paths", "G1"),
        ("Learned router and budget planner", "Random forests predict gain and cost; a greedy planner spends budget B", "G2"),
        ("Hybrid index and SQL table store", "BM25 + TF-IDF + entity graph (RRF), SQLite table store; no LLM calls", "G4 · G5"),
        ("Evaluation and research paper", "4 test splits and 4 budgets; vs random, doc-level and PyMuPDF4LLM", "G3")]
ids = Ids(s); X = []
for k, (hd, ds, gp) in enumerate(done):
    s = replace_shape(s, f"Text {4 + 4 * k}", lambda b, hd=hd: set_xywh(set_paras(b, [hd]), w=7900000))
    s = replace_shape(s, f"Text {5 + 4 * k}", lambda b, ds=ds: set_xywh(set_paras(b, [ds]), w=7950000))
    ry, rh = xywh(get(s, f"Shape {2 + 4 * k}").group(0))[1], 786130
    X.append(box(ids, f"Gap chip {k + 1}", XR - 228600 - 1463040, ry + (rh - 365760) // 2, 1463040, 365760,
                 para([run("Fills " + gp, 12, "FFFFFF", True)], "ctr"), fill=TEAL, geom="roundRect", adj=50000, anchor="ctr"))
s = add(s, "".join(X)); save(7, s)

# =============== slide 13: work done 2 of 2, gap -> what we built -> measured result
s = normalise_header(load(13))
s = text(s, "Text 0", "4 · WORK DONE (ABOUT 70% COMPLETE) · 2 OF 2"); s = text(s, "Text 1", "How TriageIngest Fills Each Gap")
for m in reversed(shapes(s)):
    b = m.group(0)
    if re.search(r'name="Text [01]"', b): continue
    s = s[:m.start()] + set_xywh(b, y=xywh(b)[1] + 228600) + s[m.end():]
rows = [("Ingestion assumed solved", "Existing: start from clean text [1, 3, 4, 6]",
         "Measure what each path loses on every page type; three paths of rising cost", p1(1 - F["fast_recall"]), "evidence lost by the text layer alone"),
        ("No page-level budget routing", "Existing: one parser for every page [5, 7]",
         "Per-page profiler, random-forest router and greedy planner under budget B",
         f"+{n1(F['vs_random_range'][0])}–{n1(F['vs_random_range'][1])} pts", "over random pages, same budget"),
        ("Cost not reported", "Existing: accuracy-only results [2, 6, 7]",
         "Every method reported as recall and CPU seconds on one cost–recall curve", f"{p1(F['heavy_vs_p4_cost_saving'])} cheaper",
         f"than PyMuPDF4LLM, +{n1(F['heavy_vs_p4_pts'])} pts recall"),
        ("Table structure lost", "Existing: tables flattened to text [3]",
         "Tables kept as column = value rows and loaded into a SQLite store", f"{p0(F['agg_sql'])} vs {p1(F['agg_rag'])}", "aggregate questions, SQL vs chunks"),
        ("Heavy orchestration", "Existing: LLM agents at query time [4, 5]",
         "No LLM calls while ingesting or retrieving; every component runs on a CPU", f"{n1(F['prof_ms_per_page'])} ms",
         f"profiling per page, {p1(F['prof_share_of_heavy'])} of heavy")]
ids = Ids(s); X = []
for k, (gap, ex, sol, val, cap) in enumerate(rows):
    ry = xywh(get(s, f"Shape {2 + 4 * k}").group(0))[1]; rh = 786130
    s = replace_shape(s, f"Text {4 + 4 * k}", lambda b, gap=gap: set_xywh(set_paras(b, [gap]).replace('sz="1700"', 'sz="1600"'), w=3150000))
    s = replace_shape(s, f"Text {5 + 4 * k}", lambda b, ex=ex: set_xywh(set_paras(b, [ex]).replace('sz="1400"', 'sz="1200"').replace(f'val="{INK}"', f'val="{MUTED}"'), w=3150000))
    X.append(arrow(ids, f"Gap arrow {k + 1}", 4880000, ry + rh // 2, 5250000, ry + rh // 2, lw=25400))
    X.append(tbox(ids, f"Solution {k + 1}", 5380000, ry + 60000, 3350000, rh - 120000, para([run(sol, 13, INK)], ln=100), anchor="ctr"))
    X.append(tbox(ids, f"Result {k + 1}", 8900000, ry + 70000, 2380000, rh - 140000,
                  para([run(val, 18, TEAL, True, HEAD)], ln=90, after=2) + para([run(cap, 10.5, INK)], ln=100), anchor="ctr"))
for hx, ht in ((1026160, "GAP FOUND IN EXISTING WORK"), (5380000, "WHAT TRIAGEINGEST DOES"), (8900000, "MEASURED RESULT")):
    X.append(tbox(ids, "Col " + ht, hx, 1530000, 3000000, 230000, para([run(ht, 10.5, TEAL, True)])))
s = add(s, "".join(X)); save(13, s)

# =============== slide 8: work in progress (remaining ~30%) + progress bar
s = normalise_header(load(8))
s = text(s, "Text 0", "5 · WORK IN PROGRESS (REMAINING 30%)"); s = text(s, "Text 1", "Remaining Work")
s = text(s, "Text 4", "Test on real public PDFs with tables and scans", "Add LLM answer generation (EM/F1, faithfulness)",
         "Table and OCR quality metrics (TEDS, CER)", "Effect of calibration-set size")
CH = 3840000
for nm in ("Shape 2", "Shape 5"): s = replace_shape(s, nm, lambda b: set_xywh(b, h=CH))
for nm in ("Text 4", "Text 7"): s = replace_shape(s, nm, lambda b: set_xywh(b, h=2900000).replace("<a:normAutofit/>", "<a:noAutofit/>"))
cy0 = xywh(get(s, "Shape 2").group(0))[1]
ids = Ids(s); X = []
by = cy0 + CH + 320040; bh = 420624; dw = int(W * 0.70)
X.append(tbox(ids, "Progress label", X0, by - 10000, 2200000, bh, para([run("PROJECT PROGRESS", 10.5, TEAL, True)]), anchor="ctr"))
bx = X0 + 2011680; bw = W - 2011680; dw = int(bw * 0.70)
X.append(box(ids, "Progress done", bx, by, dw, bh, para([run("Done ≈70%: corpus, paths, router, index, evaluation, paper", 12, "FFFFFF", True)]),
             fill=TEAL, geom="rect", anchor="ctr", ins=(137160, 0, 91440, 0)))
X.append(box(ids, "Progress remaining", bx + dw, by, bw - dw, bh, para([run("Remaining ≈30%", 12, INK, True)], "ctr"), fill="E3DDCF", geom="rect", anchor="ctr"))
s = add(s, "".join(X)); save(8, s)

# =============== slides 9, 12: results
s = normalise_header(load(9)); s = text(s, "Text 0", "6 · RESULTS (1 OF 2)"); save(9, s)
s = normalise_header(load(12)); s = text(s, "Text 0", "6 · RESULTS (2 OF 2)"); s = text(s, "Text 1", "Comparison with Baselines"); save(12, s)

# =============== slide 10: conclusion (one more line: the gaps are covered)
s = normalise_header(load(10))
s = text(s, "Text 0", "7 · CONCLUSION")
s = text(s, "Text 2", f"Page-level routing turns cost into a dial: {r3(F['page_rf_30_recall'])} recall at {p1(F['page_rf_30_costfrac'])} of the heavy cost and {r3(F['page_rf_70_recall'])} at {p1(F['page_rf_70_costfrac'])}",
         f"It beats random page selection by {n1(F['vs_random_range'][0])}–{n1(F['vs_random_range'][1])} points at equal budget; its {n1(F['vs_doc_range'][0])}–{n1(F['vs_doc_range'][1])} point edge over document-level routing is not significant",
         f"The heavy path beats PyMuPDF4LLM by {n1(F['heavy_vs_p4_pts'])} points at {p1(F['heavy_vs_p4_cost_saving'])} lower cost; the SQL store answers {p0(F['agg_sql'])} of aggregate questions",
         "Each gap found in the literature (G1–G5) is covered by a working component with a measured result")
s = replace_shape(s, "Text 2", lambda b: set_xywh(b, h=2900000))
ty = xywh(get(s, "Text 2").group(0))[1]
s = replace_shape(s, "Text 3", lambda b: set_xywh(b, y=ty + 2900000 + 182880))
save(10, s)

# =============== slide 14: thank you (copy of the cover)
s = load(14)
s = text(s, "Text 0", "QUESTIONS AND DISCUSSION"); s = text(s, "Text 1", "Thank You")
s = text(s, "Text 2", "TriageIngest: Efficient Heterogeneous Data Ingestion for Retrieval-Augmented Generation")
save(14, s)
print("edited")
