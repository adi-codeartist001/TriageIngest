"""Turn the REAL-document benchmark OHR-Bench (opendatalab, ICCV 2025, CC-BY-4.0, research use) into our test format.

  python scripts/real_data.py ohr --docs 60                       # -> data/real_cal/ and data/real_test/  (30 + 30 documents)
  python scripts/real_data.py ohr --docs 12 --max-pages 25        # tiny slice for a quick try

What it does
  1. downloads the per-page ground-truth text (OHR-Bench_v2.parquet, 160 MB) and the question file (data/qas_v2.json, GitHub);
  2. keeps questions that are answerable by string matching: ONE evidence page, a Numeric/String answer of at most 8 words,
     evidence from text or tables, and the answer really appears in that page's ground-truth text (Yes/No, formula and
     reading-order questions are dropped; see --sources);
  3. picks N documents spread over the domains (law, finance, news, manual, textbook, academic, administration);
  4. fetches ONLY those PDFs out of the 1.5 GB pdfs.zip (HTTP range reads, no full download);
  5. splits the documents 50/50 into a calibration set (router training) and a test set, like our synthetic data;
  6. writes manifest.json (every page of every PDF + the questions) and truth.json (ground-truth text per page).

Evidence rule for real data (installed by `install_real_evidence()`): a question counts as "found" when a retrieved chunk
comes from the RIGHT page of the RIGHT file and contains the gold answer text (after removing $, commas and LaTeX marks).
This is stricter than the synthetic rule, which only needed the answer text to appear in any chunk."""
import argparse, json, re, pathlib, collections, random, urllib.request, zipfile
import pymupdf

REPO = "opendatalab/OHR-Bench"
QAS_URL = "https://raw.githubusercontent.com/opendatalab/OHR-Bench/main/data/qas_v2.json"


# ------------------------------------------------------------------ evidence rule for real documents
def norm(s):
    s = str(s).lower().replace("\\textonehalf", "½").replace("\\$", " ").replace("$", " ").replace("\\%", "%")
    s = re.sub("[−‒–—―]", "-", s)   # unicode minus / dashes -> "-" ("-79.4%" is often printed with a real minus sign)
    s = re.sub(r"(?<=\d),(?=\d{3})", "", s); s = re.sub(r"[\\{}|&]", " ", s); s = re.sub(r"\s+%", "%", s)
    return " ".join(s.split())


def is_num(s): return re.fullmatch(r"-?\d+(?:\.\d+)?", s) is not None


_CJK = re.compile("[぀-ヿ㐀-鿿가-힯]")


def squash(s): return re.sub(r"[\W_]+", "", s)


def contains(text_norm, g, loose=False):
    """strict: whole-number / whole-word match.  loose (evidence checking only): a MULTI-WORD or punctuated or CJK answer also
    matches when it equals the text after dropping spaces and punctuation ("E 5 mistral-7b" vs "E5mistral-7b",
    "shri d. g. shah" vs "Shri D.G. Shah", "twenty-five percent ( 25% )" vs "twenty-five percent (25%)").
    Numbers and single words stay strict, so a number can never match inside a longer number."""
    pat = rf"(?<![\d.]){re.escape(g)}(?!\d|\.\d)" if is_num(g) else rf"(?<!\w){re.escape(g)}(?!\w)"
    if re.search(pat, text_norm) is not None: return True
    if loose and not is_num(g) and (re.search(r"[^\w]", g) or _CJK.search(g)) and len(squash(g)) >= 4: return squash(g) in squash(text_norm)
    return False


def ev_real(chunk, q):
    """chunk is "[file pN] text": evidence only if it is from the question's own page AND contains the gold answer (loose rule)"""
    if not chunk.startswith(f"[{q['doc']} p{q['page'] + 1}] "): return False
    return contains(norm(chunk[chunk.index("] ") + 2:]), norm(q.get("gold", q["keys"][0])), loose=True)


def install_real_evidence():
    import pipeline as P
    P.ev = ev_real


# ------------------------------------------------------------------ OHR-Bench download + selection
def safe(name): return re.sub(r"[^A-Za-z0-9._-]+", "_", name)[:110]


def load_qas(path=None):
    if path: return json.load(open(path))
    cache = pathlib.Path("data/_downloads/qas_v2.json")
    if not cache.exists():
        cache.parent.mkdir(parents=True, exist_ok=True); print("downloading", QAS_URL)
        req = urllib.request.Request(QAS_URL, headers={"User-Agent": "triageingest/1.0"}); cache.write_bytes(urllib.request.urlopen(req, timeout=120).read())
    return json.load(open(cache))


def load_gt():
    import pandas as pd
    from huggingface_hub import hf_hub_download
    p = hf_hub_download(REPO, "OHR-Bench_v2.parquet", repo_type="dataset")
    df = pd.read_parquet(p, columns=["domain", "doc_name", "page_idx", "gt_text"])
    return {(r.doc_name, int(r.page_idx)): r.gt_text for r in df.itertuples()}, df.groupby("doc_name").size().to_dict()


def norm_select(s):
    """the ORIGINAL normaliser, kept only for choosing questions/documents so the selection (and the 60 documents for a given
    seed) never changes when the evidence matcher above is improved"""
    s = str(s).lower().replace("\\$", " ").replace("$", " ").replace("\\%", "%")
    s = re.sub(r"(?<=\d),(?=\d{3})", "", s); s = re.sub(r"[\\{}|&]", " ", s); s = re.sub(r"\s+%", "%", s)
    return " ".join(s.split())


def select_qas(qas, gt, sources, forms=("Numeric", "String")):
    out = []
    for x in qas:
        p = x["evidence_page_no"]
        if not isinstance(p, int) or x["answer_form"] not in forms or x["evidence_source"] not in sources: continue
        a = norm_select(x["answers"])
        if len(a) < 2 or len(a.split()) > 8: continue
        t = gt.get((x["doc_name"], p))
        if t is not None and contains(norm_select(t), a): out.append(x)
    return out


def pick_docs(sel, npages, n, max_pages, seed, min_q=2):
    by = collections.defaultdict(list)
    for x in sel: by[x["doc_name"]].append(x)
    cands = collections.defaultdict(list)
    for d, qs in by.items():
        if len(qs) >= min_q and npages.get(d, 999) <= max_pages: cands[d.split("/")[0]].append(d)
    rng = random.Random(seed); [rng.shuffle(v) for v in cands.values()]
    order = sorted(cands, key=lambda k: -len(cands[k])); picked = []
    while len(picked) < n and any(cands.values()):
        for dom in order:
            if cands[dom] and len(picked) < n: picked.append(cands[dom].pop())
    return sorted(picked), by


def open_zip():
    try:
        from huggingface_hub import HfFileSystem
        return zipfile.ZipFile(HfFileSystem().open(f"datasets/{REPO}/pdfs.zip", "rb"))
    except Exception as e:
        from huggingface_hub import hf_hub_download
        print("remote zip access failed (", e, ") -> downloading the full 1.5 GB zip once"); return zipfile.ZipFile(hf_hub_download(REPO, "pdfs.zip", repo_type="dataset"))


def build(a):
    qas = load_qas(a.qas); gt, npages = load_gt(); sources = set(a.sources.split(","))
    sel = select_qas(qas, gt, sources)
    print(f"questions in file: {len(qas)} | usable (1 page, Numeric/String, {sorted(sources)}, answer is in the page text): {len(sel)}")
    excl = set()   # documents already used by other splits (e.g. --exclude real): a held-out split must not share any document with them
    for t in filter(None, a.exclude.split(",")):
        for sp in ("cal", "test"):
            f = pathlib.Path("data") / f"{t}_{sp}" / "manifest.json"
            if f.exists(): excl |= {pg["doc"] for pg in json.load(open(f))["pages"]}
    if excl:
        n0 = len({x["doc_name"] for x in sel}); sel = [x for x in sel if safe(x["doc_name"]) + ".pdf" not in excl]
        print(f"excluding {len(excl)} documents used by [{a.exclude}]: candidate documents {n0} -> {len({x['doc_name'] for x in sel})}")
    docs, by = pick_docs(sel, npages, a.docs, a.max_pages, a.seed)
    if not docs: raise SystemExit("no documents matched; relax --max-pages / --sources")
    z = open_zip(); rng = random.Random(a.seed); info = collections.defaultdict(dict)
    for split in ("cal", "test"):   # a new selection invalidates everything cached from an earlier one
        old = pathlib.Path("data") / f"{a.tag}_{split}"
        if old.exists():
            for f in list(old.glob("*.pdf")) + [old / "cache.pkl", old / "manifest.json", old / "truth.json"] + list((old / "partial").glob("*.pkl")):
                try: f.unlink()
                except OSError: pass
    for i, d in enumerate(docs):   # alternate over the (domain, name)-sorted list: both splits get every domain
        split = "cal" if i % 2 == 0 else "test"; out = pathlib.Path("data") / f"{a.tag}_{split}"; out.mkdir(parents=True, exist_ok=True)
        fname = safe(d) + ".pdf"; info[split][d] = out / fname
        if not (out / fname).exists(): (out / fname).write_bytes(z.read(d + ".pdf"))
    for split, docmap in info.items():
        out = pathlib.Path("data") / f"{a.tag}_{split}"; pages, qa, truth = [], [], []
        for d, path in sorted(docmap.items()):
            n = len(pymupdf.open(str(path))); qs = list(by[d]); rng.shuffle(qs); qs = [x for x in qs if x["evidence_page_no"] < n][:a.max_q_per_doc]
            per_page = collections.defaultdict(list)
            for x in qs:
                q = dict(id=len(qa), doc=path.name, page=x["evidence_page_no"], kind=x["evidence_source"], q=x["questions"], gold=str(x["answers"]),
                         keys=[norm(x["answers"])], qtype=x["answer_form"], domain=d.split("/")[0], evidence_context=str(x.get("evidence_context", ""))[:300])
                qa.append(q); per_page[q["page"]].append(q["id"])
            for p in range(n):
                kinds = [qa[i]["kind"] for i in per_page.get(p, [])]
                pages.append(dict(doc=path.name, page=p, kind=kinds[0] if kinds else "none", dtype=d.split("/")[0], qids=per_page.get(p, [])))
                truth.append(dict(doc=path.name, page=p, text=gt.get((d, p), "")))
        json.dump(dict(pages=pages, qa=qa), open(out / "manifest.json", "w"), indent=1); json.dump(truth, open(out / "truth.json", "w"))
        print(f"{out}: {len(docmap)} docs, {len(pages)} pages, {len(qa)} questions | domains {dict(collections.Counter(q['domain'] for q in qa))} | sources {dict(collections.Counter(q['kind'] for q in qa))}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True); o = sp.add_parser("ohr")
    o.add_argument("--docs", type=int, default=60); o.add_argument("--tag", default="real"); o.add_argument("--seed", type=int, default=0)
    o.add_argument("--max-pages", type=int, default=40, help="skip documents longer than this (keeps extraction time down)")
    o.add_argument("--max-q-per-doc", type=int, default=12); o.add_argument("--sources", default="text,table")
    o.add_argument("--exclude", default="", help="comma list of tags whose documents must not be reused, e.g. real,real2")
    o.add_argument("--qas", help="path to a local qas_v2.json (default: download from GitHub)")
    build(ap.parse_args())
