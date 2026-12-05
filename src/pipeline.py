"""Cost-aware heterogeneous ingestion: profiler, 3 extraction paths, hybrid index (BM25 + TF-IDF + SQL)."""
import os
os.environ.setdefault("OMP_THREAD_LIMIT", "1")
import re, csv, json, time, sqlite3, pathlib, functools
import numpy as np, pymupdf, pytesseract
from PIL import Image
from scipy import ndimage as ndi
from rank_bm25 import BM25Okapi
from sklearn.feature_extraction.text import TfidfVectorizer
from collections import Counter as collections_counter

PATHS = ["fast", "medium", "heavy"]
# switchable improvements, all OFF by default (so every cache and result made before stays valid). Turn on with the environment
# variable TRIAGE_OPTS="guard,..." or by adding names to this set; refresh_cache.py --variant NAME --opts ... builds a cache with them.
OPTS = set(filter(None, os.environ.get("TRIAGE_OPTS", "").split(",")))
GUARD_MIN = 0.9   # "guard": a rebuilt table must keep at least this share of the words that were inside its box
FEATS = ["n_words", "digit_ratio", "num_tok_frac", "num_line_frac", "n_lines", "n_imgs", "img_area", "n_draw", "has_text", "fmt_csv", "avg_word_len"]
NUM = re.compile(r"^-?\d+(?:\.\d+)?$")
_docs = {}


IMAGE_EXT = (".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp")
STRUCT_EXT = (".txt", ".md", ".tsv", ".xlsx", ".docx")          # non-PDF formats read natively (CSV keeps its own branch)
SUPPORTED_EXT = (".pdf", ".csv") + IMAGE_EXT + STRUCT_EXT


def _doc(p):
    """PDF pages; an image file becomes a one-page PDF with no text layer, so it is profiled and routed like a scan"""
    if p not in _docs:
        if p.lower().endswith(IMAGE_EXT):
            src = pymupdf.open(p); _docs[p] = pymupdf.open("pdf", src.convert_to_pdf()); src.close()
        else: _docs[p] = pymupdf.open(p)
    return _docs[p]


def n_units(path):
    """how many routable units a file has: PDF pages, spreadsheet sheets, otherwise 1"""
    s = path.lower()
    if s.endswith(".pdf") or s.endswith(IMAGE_EXT): return len(_doc(path))
    if s.endswith(".xlsx"):
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True); n = len(wb.sheetnames); wb.close(); return n
    return 1


def _rows_to_table(rows, ctx):
    """first non-empty row = header; keep rows with the header's width; entity column must be non-empty"""
    rows = [[("" if v is None else (f"{v:g}" if isinstance(v, float) else str(v))).strip() for v in r] for r in rows]
    rows = [r for r in rows if any(r)]
    if len(rows) < 2: return None
    w = max(len(r) for r in rows); rows = [r + [""] * (w - len(r)) for r in rows]
    while w > 1 and not any(r[w - 1] for r in rows): rows = [r[:w - 1] for r in rows]; w -= 1
    header, body = rows[0], [r for r in rows[1:] if r[0]]
    return dict(ctx=ctx, header=header, rows=body) if len(header) >= 2 and body else None


@functools.lru_cache(maxsize=256)
def read_struct(path, page=0):
    """(text, tables) for .txt / .md / .tsv / .xlsx (one sheet per unit) / .docx (paragraphs + native tables)"""
    p = pathlib.Path(path); s = p.suffix.lower()
    if s in (".txt", ".md"): return p.read_text(errors="replace"), []
    if s == ".tsv":
        t = _rows_to_table(list(csv.reader(p.read_text(errors="replace").splitlines(), delimiter="\t")), p.stem); return "", [t] if t else []
    if s == ".xlsx":
        import openpyxl
        wb = openpyxl.load_workbook(path, read_only=True, data_only=True); ws = wb[wb.sheetnames[page]]
        t = _rows_to_table(list(ws.iter_rows(values_only=True)), f"{p.stem} {ws.title}"); wb.close(); return "", [t] if t else []
    if s == ".docx":
        import docx
        d = docx.Document(path); paras = [x.text for x in d.paragraphs if x.text.strip()]; tables = []
        for tb in d.tables:   # caption = nearest non-empty paragraph before the table, else the file name
            from docx.text.paragraph import Paragraph
            prev = tb._element.getprevious(); ctx = p.stem
            while prev is not None:
                if prev.tag.endswith("}p") and Paragraph(prev, d).text.strip(): ctx = Paragraph(prev, d).text.strip(); break
                prev = prev.getprevious()
            t = _rows_to_table([[c.text for c in r.cells] for r in tb.rows], ctx)
            if t: tables.append(t)
        return "\n".join(paras), tables
    raise ValueError(f"unsupported format: {path}")


def _table_text(tables): return "\n".join(" ".join([t["ctx"]] + t["header"]) + "\n" + "\n".join(" ".join(r) for r in t["rows"]) for t in tables)


STOP = set("a an the of in on at to is are was were what which who whom how many much did does do for by with and or from as it its this that".split())


def tok(s): return re.findall(r"\w+", s.lower())


def tok_ret(s): return [t for t in tok(s) if t not in STOP]   # retrieval tokenizer (stopwords removed)


def chunk_text(text, n=120, ov=20):
    w = text.split(); out = []
    for i in range(0, max(len(w), 1), n - ov):
        seg = w[i:i + n]
        if seg: out.append(" ".join(seg))
        if i + n >= len(w): break
    return out


# ------------------------------------------------------------------ 1. PROFILER (cheap, format-level signals)
def lines_from_words(words):
    d = {}
    for w in words: d.setdefault(round((w[1] + w[3]) / 2 / 3), []).append((w[0], w[4]))
    return [[t for _, t in sorted(v)] for _, v in sorted(d.items())]


def profile(u):
    t0 = time.perf_counter()
    if u["path"].endswith(".csv"):
        lines = [l.split() for l in pathlib.Path(u["path"]).read_text().replace(",", " ").splitlines() if l.strip()]
        imgs = area = draw = 0; csvf = 1
    elif u["path"].lower().endswith(STRUCT_EXT):
        text, tabs = read_struct(u["path"], u["page"])
        lines = [l.split() for l in (text + "\n" + _table_text(tabs)).splitlines() if l.strip()]; imgs = area = draw = 0; csvf = int(bool(tabs))
    else:
        pg = _doc(u["path"])[u["page"]]; lines = lines_from_words(pg.get_text("words")); csvf = 0
        infos = pg.get_image_info(); imgs = len(infos)
        area = sum((i["bbox"][2] - i["bbox"][0]) * (i["bbox"][3] - i["bbox"][1]) for i in infos) / (pg.rect.width * pg.rect.height)
        draw = min(len(pg.get_drawings()), 3000)
    toks = [t for l in lines for t in l]; n = len(toks); chars = sum(len(t) for t in toks) or 1
    f = dict(n_words=n, digit_ratio=sum(c.isdigit() for t in toks for c in t) / chars,
             num_tok_frac=sum(bool(NUM.match(t)) for t in toks) / max(n, 1),
             num_line_frac=sum(sum(bool(NUM.match(t)) for t in l) >= 3 for l in lines) / max(len(lines), 1),
             n_lines=len(lines), n_imgs=imgs, img_area=area, n_draw=draw, has_text=int(n >= 20), fmt_csv=csvf, avg_word_len=chars / max(n, 1))
    return [f[k] for k in FEATS], time.perf_counter() - t0


# ------------------------------------------------------------------ 2. EXTRACTION PATHS
def pdf_tables(pg, words):
    """layout-aware tables; rebuild cells from word centres (PyMuPDF extract() splits decimals)"""
    try: tabs = pg.find_tables().tables
    except Exception: return []
    if not words: return []
    cx = np.array([(w[0] + w[2]) / 2 for w in words]); cy = np.array([(w[1] + w[3]) / 2 for w in words]); out = []
    for tb in tabs:
        rows = []
        for r in tb.rows:
            cells = []
            for c in r.cells:
                if c is None: cells.append(""); continue
                m = (cx >= c[0]) & (cx <= c[2]) & (cy >= c[1]) & (cy <= c[3])
                cells.append(" ".join(words[i][4] for i in sorted(np.where(m)[0], key=lambda i: (round(words[i][1]), words[i][0]))))
            rows.append(cells)
        if len(rows) >= 3 and len(rows[0]) >= 2 and not any(NUM.match(h) for h in rows[0][1:]):
            # keep every full-width row that has ANY text. (Before: only rows whose FIRST cell was filled, which silently dropped
            # rows of real tables where the first column is blank for sub-items, and the dropped words also vanished from the page text.)
            out.append((pymupdf.Rect(tb.bbox), rows[0], [r for r in rows[1:] if len(r) == len(rows[0]) and any(c.strip() for c in r)]))
    return out


def table_retention(words, bb, header, rows):
    """share of the words inside the table box that survive in the rebuilt table (1.0 = nothing lost)"""
    inside = collections_counter(w[4] for w in words if bb.contains(pymupdf.Point((w[0] + w[2]) / 2, (w[1] + w[3]) / 2)))
    got = collections_counter(t for cell in list(header) + [c for r in rows for c in r] for t in cell.split()); tot = sum(inside.values())
    return 1.0 if tot == 0 else sum(min(v, got[k]) for k, v in inside.items()) / tot


CAPTION_RE = re.compile(r"^(table|tab\.|figure|fig\.|chart|exhibit)\s*[\dIVX]", re.I)


def ctx_above(words, bbox):
    above = [w for w in words if w[3] <= bbox.y0 + 2]
    if not above: return ""
    ls = lines_from_words(above); return " ".join(ls[-1])


def ctx_below(words, bbox, gap=30):
    """"caption": a "Table 3 ..." / "Figure 2 ..." line directly under the table box (many documents put the caption below)"""
    below = [w for w in words if w[1] >= bbox.y1 - 2 and w[1] <= bbox.y1 + gap]
    if not below: return ""
    line = " ".join(lines_from_words(below)[0]); return line if CAPTION_RE.match(line) else ""


def table_ctx(words, bbox):
    c = ctx_above(words, bbox)
    if "caption" in OPTS:
        b = ctx_below(words, bbox)
        if b and b not in c: c = f"{c} {b}".strip()
    return c


PFX_RE = re.compile(r"^(\[[^\]]+? p(\d+)\] )(.*)$", re.S)


def _lead_words(chunk, n):
    """first n words of a chunk's text, only if it is running text (table chunks contain ' | ')"""
    return "" if " | " in chunk else " ".join(chunk.split()[:n])


def prep_chunks(chunks, head_n=8):
    """index-time switches, applied to chunks of one or more pages (each chunk starts with "[file pN] "):
    "headprefix": the page's first words (its heading) are written in front of every other chunk of that page;
    "doctitle":   the first words of the document's first page are written in front of every chunk of the document."""
    if not ({"headprefix", "doctitle"} & OPTS): return chunks
    parsed = [PFX_RE.match(c) for c in chunks]; page_head, doc_title = {}, {}
    for m in parsed:
        if not m: continue
        key = (m.group(1), int(m.group(2))); h = _lead_words(m.group(3), head_n)
        if h and key[0] not in page_head: page_head[key[0]] = h
        if h:
            name = key[0].rsplit(" p", 1)[0]
            if name not in doc_title or int(m.group(2)) < doc_title[name][0]: doc_title[name] = (int(m.group(2)), h)
    out = []
    for c, m in zip(chunks, parsed):
        if not m: out.append(c); continue
        pre, body = m.group(1), m.group(3); add = []
        if "doctitle" in OPTS and (pre.rsplit(" p", 1)[0]) in doc_title: add.append(doc_title[pre.rsplit(" p", 1)[0]][1])
        if "headprefix" in OPTS and pre in page_head and not body.startswith(page_head[pre]): add.append(page_head[pre])
        out.append(pre + (" ".join(add) + " | " if add else "") + body)
    return out


def md_chunks(prefix, ctx, header, rows, per=12):
    return [f"{prefix}{ctx} | " + " ".join(["| " + " | ".join(header) + " |"] + ["| " + " | ".join(r) + " |" for r in rows[i:i + per]])
            for i in range(0, len(rows), per)]


def row_chunks(prefix, ctx, header, rows, per=8):
    """row-serialised ("Col=value") so every value stays bound to its column; packed `per` rows per chunk so chunk
    length matches the other paths (tiny per-row chunks skew BM25 length normalisation across a mixed index)"""
    ser = ["; ".join(f"{h}={v}" for h, v in zip(header, r) if v.strip()) for r in rows]   # blank cells are left out, not written as "col="
    return [f"{prefix}{ctx} | " + " || ".join(ser[i:i + per]) for i in range(0, len(ser), per)]


def sql_cost_touch(tables):
    con = sqlite3.connect(":memory:")
    for i, t in enumerate(tables):
        con.execute(f"CREATE TABLE t{i} ({','.join('c%d TEXT' % j for j in range(len(t['header'])))})")
        con.executemany(f"INSERT INTO t{i} VALUES ({','.join('?' * len(t['header']))})", t["rows"])
    con.close()


LINE_PX = 40   # minimum straight-run length (px at 200 dpi) treated as a table rule; glyph strokes longer than this (fonts > ~18 pt) get erased


def remove_lines(img, line_px=None):
    line_px = line_px or LINE_PX; a = np.asarray(img); dark = a < 150
    m = ndi.binary_opening(dark, structure=np.ones((1, line_px))) | ndi.binary_opening(dark, structure=np.ones((line_px, 1)))
    m = ndi.binary_dilation(m, structure=np.ones((3, 3)))
    return Image.fromarray(np.where(m, 255, a).astype("uint8"))


def deskew(img, max_deg=3.0, step=0.25):
    """"deskew": rotate by the angle (within +-max_deg) that makes the text rows sharpest (projection-profile variance on a 1/4-size copy)"""
    small = np.asarray(img.resize((max(img.width // 4, 1), max(img.height // 4, 1)))) < 150
    if small.sum() < 50: return img
    best, ang = -1.0, 0.0
    for a in np.arange(-max_deg, max_deg + step / 2, step):
        v = ndi.rotate(small.astype(np.uint8), a, reshape=False, order=0).sum(1).astype(float).var()
        if v > best: best, ang = v, float(a)
    return img if ang == 0.0 else img.rotate(ang, resample=Image.BILINEAR, expand=False, fillcolor=255)


def ocr(pg, psm, clean):
    dpi = 300 if "ocr300" in OPTS else 200   # "ocr300": scan at 300 dpi (line-removal length scales with it)
    pix = pg.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY); img = Image.frombytes("L", [pix.width, pix.height], pix.samples)
    if "deskew" in OPTS: img = deskew(img)
    if clean: img = remove_lines(img, LINE_PX * dpi // 200)
    if "ocrpsm3" in OPTS and psm == 6: psm = 3   # "ocrpsm3": automatic page segmentation (columns) instead of one uniform block
    return pytesseract.image_to_string(img, config=f"--psm {psm}")


def _clean(t): return t.strip("|!~*“”\"'‘’:;,_-—[](){}")


def recover_tables(text):
    """rebuild (header, rows) from OCR lines: header = nearest numeric-free line with >=3 tokens above first data row"""
    lines = [[c for c in (_clean(t) for t in l.split()) if c] for l in text.splitlines()]; lines = [l for l in lines if l]
    ctx = " ".join(lines[0]) if lines else ""; header = None; rows = []
    for j, l in enumerate(lines):
        nums = sum(bool(NUM.match(t)) for t in l)
        if nums >= 3 and not NUM.match(l[0]):
            if header is None:
                for k in range(j - 1, -1, -1):
                    if len(lines[k]) >= 3 and not any(NUM.match(t) for t in lines[k]): header = lines[k]; break
            if header and len(l) == len(header) and all(NUM.match(t) for t in l[1:]): rows.append(l)
    return [dict(ctx=ctx, header=header, rows=rows)] if header and len(rows) >= 2 else []


def extract(u, path):
    t0 = time.perf_counter(); name = pathlib.Path(u["path"]).name
    prefix = f"[{name} p{u['page'] + 1}] "; chunks, tables = [], []
    if u["path"].endswith(".csv"):
        raw = pathlib.Path(u["path"]).read_text()
        if path == "fast": chunks = [prefix + c for c in chunk_text(raw.replace(",", " "))]
        else:
            rd = list(csv.reader(raw.splitlines())); header, rows = rd[0], rd[1:]; ctx = pathlib.Path(name).stem
            if path == "medium": chunks = md_chunks(prefix, ctx, header, rows)
            else:
                chunks = row_chunks(prefix, ctx, header, rows); tables = [dict(ctx=ctx, header=header, rows=rows)]; sql_cost_touch(tables)
        return dict(chunks=chunks, tables=tables, sec=time.perf_counter() - t0)
    if u["path"].lower().endswith(STRUCT_EXT):   # native formats: fast = flattened text, medium = markdown tables, heavy = row-bound chunks + SQL
        text, tabs = read_struct(u["path"], u["page"]); chunks = [prefix + c for c in chunk_text(text)]
        if path == "fast": chunks += [prefix + c for c in chunk_text(_table_text(tabs).replace(",", " "))]
        else:
            for t in tabs:
                chunks += md_chunks(prefix, t["ctx"], t["header"], t["rows"]) if path == "medium" else row_chunks(prefix, t["ctx"], t["header"], t["rows"])
            if path == "heavy" and tabs: tables = [dict(t) for t in tabs]; sql_cost_touch(tables)
        return dict(chunks=chunks, tables=tables, sec=time.perf_counter() - t0)
    pg = _doc(u["path"])[u["page"]]
    if path == "fast":
        chunks = [prefix + c for c in chunk_text(pg.get_text("text"))]
        return dict(chunks=chunks, tables=[], sec=time.perf_counter() - t0)
    words = pg.get_text("words"); tbs = pdf_tables(pg, words); rest = []
    if "guard" in OPTS: tbs = [t for t in tbs if table_retention(words, *t) >= GUARD_MIN]   # a table that lost words stays plain text
    for w in words:
        if not any(bb.contains(pymupdf.Point((w[0] + w[2]) / 2, (w[1] + w[3]) / 2)) for bb, _, _ in tbs): rest.append(w)
    text = " ".join(" ".join(l) for l in lines_from_words(rest))
    for bb, header, rows in tbs:
        ctx = table_ctx(words, bb)
        if path == "medium": chunks += md_chunks(prefix, ctx, header, rows)
        else: chunks += row_chunks(prefix, ctx, header, rows); tables.append(dict(ctx=ctx, header=header, rows=rows))
    if path == "heavy":
        if len(words) < 20:   # scanned page -> line removal + OCR + table recovery
            o = ocr(pg, 6, True); text = o; rec = recover_tables(o)
            for t in rec: chunks += row_chunks(prefix, t["ctx"], t["header"], t["rows"]); tables.append(t)
        elif pg.get_image_info():   # chart / figure: OCR the raster, keep caption from text layer
            text = text + " " + " ".join(ocr(pg, 11, False).split())
        if tables: sql_cost_touch(tables)
    chunks += [prefix + c for c in chunk_text(text)]
    return dict(chunks=chunks, tables=tables, sec=time.perf_counter() - t0)


def process(u):
    feats, ps = profile(u)
    return dict(id=u["id"], feats=feats, prof_sec=ps, res={p: extract(u, p) for p in PATHS})


# ------------------------------------------------------------------ 3. HYBRID INDEX + EVIDENCE
@functools.lru_cache(maxsize=None)
def _pat(key):
    k = re.escape(key.lower())
    return re.compile(rf"(?<![\d.]){k}(?!\d)" if NUM.match(key) else rf"(?<!\w){k}(?!\w)")


def ev(chunk, q): c = chunk.lower(); return all(_pat(k).search(c) for k in q["keys"])


SQL_LLM = None   # set by generate.make_sql_hook(...) when the "llmsql" switch is used


class SqlStore:
    def __init__(self, tables):
        self.con = sqlite3.connect(":memory:", check_same_thread=False); self.meta = []
        for i, t in enumerate(tables):
            cols = [f"c{j}" for j in range(len(t["header"]))]
            self.con.execute(f"CREATE TABLE t{i} ({','.join(c + ' TEXT' for c in cols)})")
            self.con.executemany(f"INSERT INTO t{i} VALUES ({','.join('?' * len(cols))})", [r for r in t["rows"] if len(r) == len(cols)])
            self.meta.append(dict(i=i, ctx=t["ctx"].lower(), cols=[h.lower() for h in t["header"]], ents={r[0].lower() for r in t["rows"]}))

    def llm_lookup(self, q):
        """"llmsql": when the rule-based lookup finds nothing, an LLM writes one read-only SELECT over the most relevant tables (see generate.make_sql_hook)"""
        if "llmsql" not in OPTS or SQL_LLM is None or not self.meta: return None
        return SQL_LLM(q, self)

    def lookup(self, q):
        qw = set(tok(q)); cands = []
        for m in self.meta:
            ch = [j for j, c in enumerate(m["cols"]) if j > 0 and c in qw]; eh = [e for e in m["ents"] if e in qw]
            if ch and eh: cands.append((m, ch[0], eh[0]))
        if not cands: return None
        codes = [t for t in qw if re.fullmatch(r"[tf]\d+", t)]
        sel = [c for c in cands if any(code in c[0]["ctx"] for code in codes)] or cands; vals = set()
        for m, j, e in sel:
            r = self.con.execute(f"SELECT c{j} FROM t{m['i']} WHERE lower(c0)=?", (e,)).fetchone()
            if r: vals.add(r[0])
        return vals.pop() if len(vals) == 1 else None


ENT_RE = re.compile(r"[A-Z][A-Za-z]+(?:-\d+)?|[TF]\d{3,}")
ALL_USE = ("bm25", "tfidf", "dense", "graph")
DEFAULT_USE = ("bm25", "tfidf", "graph")   # chosen on the CALIBRATION split by ablate.py (best MRR/nDCG@10); dense-LSA hurt ranking
_EMB = {}


def dense_encoder():
    """Dense vectors. Offline default = LSA (TF-IDF -> truncated SVD, fit on the index itself, no model download).
    RAG_EMBEDDER=minilm switches to a neural sentence-transformer (needs HuggingFace access)."""
    return os.environ.get("RAG_EMBEDDER", "lsa")


# fastembed (ONNX, no torch; optional dependency, imported lazily): RAG_EMBEDDER=fe-minilm | fe-bge | fe-e5
FE_MODELS = {"fe-minilm": ("sentence-transformers/all-MiniLM-L6-v2", "", ""),
             "fe-bge": ("BAAI/bge-small-en-v1.5", "Represent this sentence for searching relevant passages: ", ""),
             "fe-e5": ("intfloat/multilingual-e5-small", "query: ", "passage: ")}


class FastEmbedder:
    def __init__(self, key):
        from fastembed import TextEmbedding
        name, self.qp, self.dp = FE_MODELS[key]
        if key == "fe-e5":   # not in fastembed's built-in list: register it as a custom model (mean pooling, normalised)
            from fastembed.common.model_description import PoolingType, ModelSource
            try: TextEmbedding.add_custom_model(model=name, pooling=PoolingType.MEAN, normalization=True, sources=ModelSource(hf=name), dim=384, model_file="onnx/model.onnx")
            except ValueError: pass   # already registered
        self.m = TextEmbedding(model_name=name)

    def docs(self, texts):
        memo = self.__dict__.setdefault("memo", {}); new = [t for t in dict.fromkeys(texts) if t not in memo]   # same chunk text is embedded once per run
        if new:
            for t, v in zip(new, self.m.embed([self.dp + t for t in new], batch_size=64)): memo[t] = v
        return np.array([memo[t] for t in texts])
    def query(self, q): return np.array(list(self.m.embed([self.qp + q])))


def _l2(a):
    n = np.linalg.norm(a, axis=1, keepdims=True); return a / np.maximum(n, 1e-9)


class Index:
    """Multi-signal index: BM25 + TF-IDF (sparse), dense vectors, entity graph (personalised PageRank), SQL tables.
    Each signal is a ranked list; the lists chosen by `use` are fused with reciprocal-rank fusion."""

    def __init__(self, chunks, tables, graph=True, dense=True):
        self.chunks = chunks = prep_chunks(chunks); self.sql = SqlStore(tables); n = len(chunks)
        self.bm = BM25Okapi([tok_ret(c) for c in chunks]); self.tf = TfidfVectorizer(token_pattern=r"\w+", ngram_range=(1, 2), sublinear_tf=True, stop_words=sorted(STOP))
        self.M = self.tf.fit_transform(chunks); self.Z = None; self.W = None
        if dense and n > 3:
            if dense_encoder() in FE_MODELS:
                if dense_encoder() not in _EMB: _EMB[dense_encoder()] = FastEmbedder(dense_encoder())
                self.fe = _EMB[dense_encoder()]
                self.Z = _l2(self.fe.docs(chunks))
            elif dense_encoder() == "minilm":
                from sentence_transformers import SentenceTransformer
                self.st = _EMB.setdefault("m", SentenceTransformer("all-MiniLM-L6-v2")); self.Z = _l2(self.st.encode(chunks, batch_size=64))
            else:
                from sklearn.decomposition import TruncatedSVD
                self.svd = TruncatedSVD(min(128, n - 1), random_state=0, algorithm="randomized", n_iter=3); self.Z = _l2(self.svd.fit_transform(self.M))
        if graph: self._build_graph()

    # ---- entity graph: bipartite chunk--entity, edge weight = IDF; hubs (entities in >3 % of chunks) pruned
    def _build_graph(self):
        from scipy import sparse
        ents = [set(m.lower() for m in ENT_RE.findall(c)) for c in self.chunks]; df = collections_counter(e for s in ents for e in s)
        n = len(self.chunks); keep = {e: j for j, e in enumerate(sorted(e for e, c in df.items() if c <= max(3, 0.03 * n)))}
        r, c, v = [], [], []
        for i, s in enumerate(ents):
            for e in s:
                if e in keep: r.append(i); c.append(keep[e]); v.append(np.log(n / df[e]))
        self.vocab = keep; self.W = sparse.csr_matrix((v, (r, c)), shape=(n, max(len(keep), 1)))
        self.cs = np.asarray(self.W.sum(0)).ravel() + 1e-9; self.rs = np.asarray(self.W.sum(1)).ravel() + 1e-9

    def graph_scores(self, q, alpha=0.5, hops=2):
        e0 = np.zeros(self.W.shape[1])
        for t in ENT_RE.findall(q.title() if q.islower() else q):
            j = self.vocab.get(t.lower())
            if j is not None: e0[j] = 1.0
        if e0.sum() == 0: return np.zeros(len(self.chunks))
        e0 /= e0.sum(); e = e0
        for _ in range(hops):
            c = self.W @ (e / self.cs); e = alpha * e0 + (1 - alpha) * (self.W.T @ (c / self.rs))
        return self.W @ (e / self.cs)

    def lists(self, q, use):
        out = []
        if "bm25" in use: out.append(self.bm.get_scores(tok_ret(q)))
        if "tfidf" in use: out.append((self.M @ self.tf.transform([q]).T).toarray().ravel())
        if "dense" in use and self.Z is not None:
            z = self.fe.query(q) if dense_encoder() in FE_MODELS else self.st.encode([q]) if dense_encoder() == "minilm" else self.svd.transform(self.tf.transform([q]))
            out.append(self.Z @ _l2(np.asarray(z)).ravel())
        if "graph" in use and self.W is not None: out.append(self.graph_scores(q))
        return out

    def rank(self, q, k=10, use=None):
        sc = {}
        for s in self.lists(q, use or DEFAULT_USE):
            if not np.any(s): continue
            for r, i in enumerate(np.argsort(-s)[:50]): sc[i] = sc.get(i, 0) + 1 / (60 + r)   # reciprocal-rank fusion
        return sorted(sc, key=lambda i: -sc[i])[:k]

    def search(self, q, k=5, use=None): return [self.chunks[i] for i in self.rank(q, k, use)]


def local_hits(res, qs):
    """per-page label: does this page's own representation contain the evidence / answer the question via SQL?"""
    st = SqlStore(res["tables"]) if res["tables"] else None
    return [int(any(ev(c, q) for c in res["chunks"]) or (st is not None and st.lookup(q["q"]) == q["gold"])) for q in qs]
