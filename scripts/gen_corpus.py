"""Synthetic heterogeneous corpus with ground-truth QA (text / digital tables / scans / charts / CSV).
usage: python gen_corpus.py <outdir> <seed> <n_pdf_docs> <n_csv>
Writes manifest.json (pages + QA) and truth.json (clean page text, table cells, chart values, scan quality).
Every page carries 2-3 questions whose answer exists ONLY in that page (needle facts), so the
effect of each extraction path on a page can be measured exactly."""
import sys, io, json, random, pathlib
import numpy as np
import pymupdf
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image, ImageFilter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image as RLImage

SS = getSampleStyleSheet()
SURN = "Mehra Kapoor Verma Iyer Nair Bose Rao Sethi Khanna Joshi Gupta Menon Pillai Das Chopra Malhotra Bhatt Saxena Tiwari Yadav Reddy Sinha Banerjee Kulkarni Desai".split()
SUF = "Committee Foundation Council Trust Board Commission Authority Mission".split()
PROJ = "Kavach Nirman Sanjeevani Pragati Setu Udaan Jal Harit Vikas Aarogya Disha Gyan Suraksha Abhiyan Samarth Tarang".split()
METRICS = "Revenue Expenditure Output Enrolment Yield Rainfall Exports Imports Capacity Utilisation Savings Coverage".split()
CITIES = "Mumbai Delhi Chennai Kolkata Pune Jaipur Surat Indore Bhopal Patna Nagpur Kochi".split()
SYL = "ka la mi ra sha gan dev nag ora tri van sar bha mu dha ni jo ku pa se ti ha gi".split()
SFX = ["pur", "garh", "nagar", "abad", "ganj", "wal"]
ADJ = "annual detailed interim regional comprehensive preliminary consolidated independent".split()
NOUN = "coordination reporting procurement monitoring staffing outreach compliance logistics training".split()
STATE = "uneven adequate improving constrained stable under review satisfactory".split()
KINDS_W = {
    "narrative": {"text": .70, "chart": .10, "table": .10, "mixed": .10},
    "financial": {"table": .45, "mixed": .15, "text": .25, "chart": .15},
    "scan_archive": {"scan_text": .45, "scan_table": .30, "text": .15, "table": .10},
    "mixed": {"text": .30, "table": .25, "mixed": .08, "chart": .12, "scan_text": .14, "scan_table": .11},
}


class Gen:
    def __init__(self, seed):
        self.r = random.Random(seed); self.used = set(); self.n = 1000 + seed * 100

    def code(self, p):
        self.n += self.r.randint(1, 7); return f"{p}{self.n}"

    def uniq(self, fn):
        while True:
            v = fn()
            if v not in self.used: self.used.add(v); return v

    def name(self):
        s = "".join(self.r.choices(SYL, k=self.r.choice([2, 3]))) + self.r.choice(SFX)
        return s.capitalize()

    def num(self, lo, hi): return f"{self.r.uniform(lo, hi):.1f}"


def flow_text(g, nf):
    fl, qs = [], []
    sents = []
    for _ in range(nf):
        org = f"{g.r.choice(SURN)} {g.r.choice(SUF)}"; pr = g.uniq(lambda: f"Project {g.r.choice(PROJ)}-{g.r.randint(1, 999)}")
        val = g.uniq(lambda: g.num(5, 999)); yr = g.r.randint(2015, 2025)
        if g.r.random() < .5:
            sents.append(f"In {yr}, the {org} approved a budget of Rs {val} crore for {pr}.")
            qs.append(dict(q=f"What budget (in crore) did the {org} approve for {pr}?", gold=val, keys=[org, pr, val], qtype="fact"))
        else:
            sents.append(f"The {org} recorded {val} thousand beneficiaries under {pr} during {yr}.")
            qs.append(dict(q=f"How many thousand beneficiaries did the {org} record under {pr}?", gold=val, keys=[org, pr, val], qtype="fact"))
    for _ in range(g.r.randint(6, 10)):
        t = g.r.random()
        if t < .5: sents.append(f"The {g.r.choice(ADJ)} review observed that {g.r.choice(NOUN)} across the districts remained {g.r.choice(STATE)}.")
        else: sents.append(f"The {g.r.choice(SURN)} {g.r.choice(SUF)} reviewed Project {g.r.choice(PROJ)} in {g.r.randint(2015, 2025)} without further comment.")
    g.r.shuffle(sents)
    for i in range(0, len(sents), 4): fl.append(Paragraph(" ".join(sents[i:i + 4]), SS["BodyText"])); fl.append(Spacer(1, 8))
    return fl, qs


def make_table_data(g, nrows, ncols):
    cols = g.r.sample(METRICS, ncols); ents = set()
    while len(ents) < nrows: ents.add(g.name())
    ents = sorted(ents); rows = []
    seen = set()
    for e in ents:
        r = [e]
        for _ in cols:
            v = g.num(10, 9999)
            while v in seen: v = g.num(10, 9999)
            seen.add(v); r.append(v)
        rows.append(r)
    return cols, rows


def flow_table(g, nrows, nq):
    code = g.code("T"); ncols = g.r.randint(3, 5); cols, rows = make_table_data(g, nrows, ncols)
    title = f"Table {code}: {g.r.choice(ADJ).capitalize()} sectoral statistics, Zone {g.r.randint(1, 40)}"
    data = [["Entity"] + cols] + rows
    t = Table(data, rowHeights=15, colWidths=[110] + [95] * ncols)
    st = [("FONTSIZE", (0, 0), (-1, -1), 9), ("ALIGN", (1, 0), (-1, -1), "RIGHT")]
    if g.r.random() < .5: st.append(("GRID", (0, 0), (-1, -1), .5, colors.black))
    else: st += [("LINEBELOW", (0, 0), (-1, 0), .8, colors.black), ("LINEABOVE", (0, 0), (-1, 0), .8, colors.black), ("LINEBELOW", (0, -1), (-1, -1), .8, colors.black)]
    t.setStyle(TableStyle(st)); g.truth_tables.append(dict(ctx=title, header=["Entity"] + cols, rows=rows))   # ground truth for TEDS / cell F1
    qs = []
    for _ in range(nq):
        row = g.r.choice(rows); ci = g.r.randrange(ncols)
        qs.append(dict(q=f"In Table {code}, what is the {cols[ci]} of {row[0]}?", gold=row[ci + 1], keys=[row[0], cols[ci], row[ci + 1]], qtype="table"))
    return [Paragraph(title, SS["Heading3"]), Spacer(1, 4), t, Spacer(1, 8)], qs


def flow_chart(g):
    code = g.code("F"); metric = g.r.choice(METRICS); cities = g.r.sample(CITIES, g.r.randint(5, 7))
    vals = []
    while len(vals) < len(cities):
        v = g.num(5, 95)
        if v not in vals: vals.append(v)
    fig, ax = plt.subplots(figsize=(6.4, 3.6), dpi=130)
    bars = ax.barh(cities, [float(v) for v in vals], color="#4477aa"); ax.invert_yaxis()
    for b, v in zip(bars, vals): ax.text(b.get_width() + 1, b.get_y() + b.get_height() / 2, v, va="center", fontsize=11)
    ax.set_title(f"Figure {code}: {metric} index by city", fontsize=12); ax.set_xlim(0, 118)
    buf = io.BytesIO(); fig.tight_layout(); fig.savefig(buf, format="png"); plt.close(fig); buf.seek(0); g.truth_chart = dict(labels=cities, values=vals)
    qs = []
    for i in g.r.sample(range(len(cities)), 2):
        qs.append(dict(q=f"In Figure {code} ({metric} index by city), what is the value for {cities[i]}?", gold=vals[i], keys=[cities[i], vals[i]], qtype="chart"))
    return [Paragraph(f"Figure {code}", SS["Heading3"]), RLImage(buf, width=15 * cm, height=15 * cm * 3.6 / 6.4),
            Paragraph("Source: statistical yearbook, compiled by the planning division.", SS["Italic"])], qs


def build(fl):
    buf = io.BytesIO(); SimpleDocTemplate(buf, pagesize=A4, topMargin=36, bottomMargin=36).build(fl); return buf.getvalue()


def degrade(pdf_bytes, g):
    d = pymupdf.open("pdf", pdf_bytes); assert len(d) == 1
    poor = g.r.random() < .3; dpi, blur, sig = (100, .8, 16) if poor else (150, .45, 9); g.truth_poor = poor
    pix = d[0].get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY); im = Image.frombytes("L", [pix.width, pix.height], pix.samples)
    im = im.rotate(g.r.uniform(-1.2, 1.2), fillcolor=255, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(im).astype(float) + np.random.default_rng(g.r.randint(0, 10 ** 6)).normal(0, sig, (im.height, im.width))
    jb = io.BytesIO(); Image.fromarray(np.clip(a, 0, 255).astype("uint8")).save(jb, "JPEG", quality=60)
    out = pymupdf.open(); pg = out.new_page(width=595, height=842); pg.insert_image(pymupdf.Rect(0, 0, 595, 842), stream=jb.getvalue())
    return out.tobytes()


def make_page(g, kind):
    while True:
        g.truth_tables, g.truth_chart, g.truth_poor = [], None, None
        if kind in ("text", "scan_text"): fl, qs = flow_text(g, g.r.randint(2, 3))
        elif kind in ("table", "scan_table"): fl, qs = flow_table(g, g.r.randint(8, 40), 2)
        elif kind == "mixed":
            f1, q1 = flow_text(g, 2); f2, q2 = flow_table(g, g.r.randint(6, 12), 1); fl, qs = f1[:3] + f2, q1 + q2
        elif kind == "chart": fl, qs = flow_chart(g)
        pdf = build(fl)
        if len(pymupdf.open("pdf", pdf)) == 1: break
    g.truth_text = pymupdf.open("pdf", pdf)[0].get_text("text")   # text of the clean page (before scanning), = layout ground truth
    if kind.startswith("scan"): pdf = degrade(pdf, g)
    return pdf, qs


def main(out, seed, n_pdf, n_csv):
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True); g = Gen(seed)
    pages, qa, truth = [], [], []
    for d in range(n_pdf):
        dt = g.r.choice(list(KINDS_W)); w = KINDS_W[dt]; name = f"doc{seed}_{d:03d}.pdf"
        merged = pymupdf.open(); kinds = []
        for p in range(g.r.randint(6, 12)):
            k = g.r.choices(list(w), weights=list(w.values()))[0]; pdf, qs = make_page(g, k)
            merged.insert_pdf(pymupdf.open("pdf", pdf)); kinds.append(k)
            ids = []
            for q in qs:
                q.update(id=len(qa), doc=name, page=p, kind=k); qa.append(q); ids.append(q["id"])
            pages.append(dict(doc=name, page=p, kind=k, dtype=dt, qids=ids))
            truth.append(dict(doc=name, page=p, kind=k, text=g.truth_text, tables=g.truth_tables, chart=g.truth_chart, poor_scan=g.truth_poor))
        merged.save(out / name)
    for c in range(n_csv):
        code = g.code("T"); nrows = g.r.randint(40, 220); ncols = g.r.randint(3, 6); cols, rows = make_table_data(g, nrows, ncols)
        name = f"{code}.csv"
        (out / name).write_text(",".join(["Entity"] + cols) + "\n" + "\n".join(",".join(r) for r in rows) + "\n")
        ids = []
        for _ in range(3):
            row = g.r.choice(rows); ci = g.r.randrange(ncols)
            qa.append(dict(id=len(qa), doc=name, page=0, kind="csv", qtype="table", q=f"In dataset {code}, what is the {cols[ci]} of {row[0]}?",
                           gold=row[ci + 1], keys=[row[0], cols[ci], row[ci + 1]])); ids.append(len(qa) - 1)
        pages.append(dict(doc=name, page=0, kind="csv", dtype="csv", qids=ids))
        truth.append(dict(doc=name, page=0, kind="csv", text="", tables=[dict(ctx=code, header=["Entity"] + cols, rows=rows)], chart=None, poor_scan=None))
    json.dump(dict(pages=pages, qa=qa), open(out / "manifest.json", "w"), indent=1)
    json.dump(truth, open(out / "truth.json", "w"))   # per-page ground truth (clean text, tables, chart values, scan quality) for extraction_quality.py
    from collections import Counter
    print(out, "pages", len(pages), "questions", len(qa), dict(Counter(p["kind"] for p in pages)))


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]))
