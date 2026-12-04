"""Structural-fidelity metrics from the synopsis evaluation plan, per extraction path and page type, on the TEST split:

  CER / WER   OCR character / word error rate on scanned pages: heavy-path OCR text vs the clean page text
              (fast and medium read only the text layer, which a scan does not have -> nothing extracted, CER = 1).
  TEDS        tree-edit-distance similarity between the extracted table and the ground-truth table
              (Zhong et al. 2020, as used by PubTabNet / OmniDocBench): 1 = identical structure and cell text.
              A missing table scores 0. The fast path keeps no structure, so it scores 0 by definition.
  cell F1     F1 over (row entity, column, value) triples: is every value still bound to its row and column?
  parse F1    F1 over the set of unique tokens of the page (order-free; ground truth = clean page text + chart labels/values).
Ground truth comes from data/test/truth.json (written by gen_corpus.py; it reproduces the same corpus exactly).
  PYTHONPATH=src:scripts python scripts/extraction_quality.py          (~2 min: re-runs OCR on the scanned pages)
Outputs results/tables/extraction_quality.csv (by page type x path) and extraction_quality_pages.csv (per page)."""
import json, re, pathlib, sys, time, pickle, os
from multiprocessing import Pool
import numpy as np, pandas as pd
from rapidfuzz.distance import Levenshtein
from apted import APTED, Config
import pipeline as P, run_bench as R

T = pathlib.Path("results/tables"); BUDGET = float(os.environ.get("EQ_SECONDS", "1e9"))   # EQ_SECONDS=120 for resumable batches


# ------------------------------------------------------------------ TEDS (simple grid tables: table -> tr -> td)
class Node:
    def __init__(self, tag, text="", children=None): self.tag, self.text, self.children = tag, text, children or []


class TedsConfig(Config):
    def rename(self, a, b):
        if a.tag != b.tag: return 1.0
        if a.tag == "td": return Levenshtein.normalized_distance(a.text, b.text)
        return 0.0

    def children(self, n): return n.children


def _tree(header, rows):
    return Node("table", children=[Node("tr", children=[Node("td", str(c).strip()) for c in r]) for r in [header] + rows])


def _size(n): return 1 + sum(_size(c) for c in n.children)


_TEDS = {}


def teds(pred, gold):
    if pred is None: return 0.0
    key = json.dumps([pred, gold])   # medium and heavy share the same digital tables: compute once
    if key not in _TEDS:
        a, b = _tree(*pred), _tree(*gold); _TEDS[key] = 1.0 - APTED(a, b, TedsConfig()).compute_edit_distance() / max(_size(a), _size(b))
    return _TEDS[key]


def cell_f1(pred, gold):
    def triples(t):
        h, rows = t; return {(r[0].strip().lower(), h[j].strip().lower(), r[j].strip()) for r in rows for j in range(1, min(len(h), len(r)))}
    g = triples(gold)
    if pred is None or not g: return 0.0
    p = triples(pred); tp = len(p & g)
    return 0.0 if tp == 0 else 2 * tp / (len(p) + len(g))


# ------------------------------------------------------------------ text metrics
def norm(s): return " ".join(s.split())


def toks(s): return set(re.findall(r"[a-z]+|\d+(?:\.\d+)?", s.lower()))


def set_f1(p, g):
    if not g: return float("nan")
    tp = len(p & g); return 0.0 if tp == 0 else 2 * tp / (len(p) + len(g))


def chunk_text_of(res):
    """page text as the index sees it: chunks without the "[doc pN]" prefix"""
    return " ".join(re.sub(r"^\[[^\]]+\]\s*", "", c) for c in res["chunks"])


def _scan_work(a):
    """heavy path's OCR for one scanned page (same call and settings as pipeline.extract) + recovered tables"""
    path, page = a; pg = P._doc(path)[page]; o = P.ocr(pg, 6, True); return o, P.recover_tables(o)


def main():
    te = R.load("test"); truth = {(t["doc"], t["page"]): t for t in json.load(open("data/test/truth.json"))}
    units = te["units"]; scans = [i for i, u in enumerate(units) if u["kind"].startswith("scan")]
    cf = pathlib.Path("data/test/ocr_heavy.pkl"); ocr = pickle.load(open(cf, "rb")) if cf.exists() else {}; t0 = time.time()
    todo = [i for i in scans if i not in ocr]
    with Pool(2) as pool:   # resumable in batches (short command time limits); cache is reused on later runs
        for b in range(0, len(todo), 8):
            if time.time() - t0 > BUDGET: break
            ix = todo[b:b + 8]; ocr.update(zip(ix, pool.map(_scan_work, [(units[i]["path"], units[i]["page"]) for i in ix]))); pickle.dump(ocr, open(cf, "wb"))
    if any(i not in ocr for i in scans): print(f"OCR {len(ocr)}/{len(scans)} scanned pages cached; re-run to continue"); return
    rows = []
    for i, u in enumerate(units):
        t = truth[(u["doc"], u["page"])]; kind = u["kind"]
        gold_text = t["text"] + (" " + " ".join(t["chart"]["labels"] + t["chart"]["values"]) if t["chart"] else "")
        if kind == "csv": gold_text = P._table_text([dict(ctx="", header=t["tables"][0]["header"], rows=t["tables"][0]["rows"])])
        gt = [(tb["header"], tb["rows"]) for tb in t["tables"]]
        if not u["path"].endswith(".csv"):
            pg = P._doc(u["path"])[u["page"]]; words = pg.get_text("words"); digital = [(h, r) for _, h, r in P.pdf_tables(pg, words)]
        for path in P.PATHS:
            res = te["res"][i]["res"][path]; row = dict(doc=u["doc"], page=u["page"], kind=kind, path=path, poor_scan=t["poor_scan"])
            row["parse_f1"] = set_f1(toks(chunk_text_of(res)), toks(gold_text))
            if kind.startswith("scan"):
                hyp = ocr[i][0] if path == "heavy" else ""
                row["cer"] = min(1.0, Levenshtein.distance(norm(hyp), norm(t["text"])) / max(1, len(norm(t["text"]))))
                ref_w, hyp_w = norm(t["text"]).split(), norm(hyp).split()
                row["wer"] = min(1.0, Levenshtein.distance(ref_w, hyp_w) / max(1, len(ref_w)))
            if gt:   # table pages: best match per ground-truth table
                if path == "fast": pred = []
                elif kind == "csv": pred = [(tb["header"], tb["rows"]) for tb in res["tables"]] or [(t["tables"][0]["header"], t["tables"][0]["rows"])]   # medium/heavy parse the CSV natively
                elif kind.startswith("scan"): pred = [(x["header"], x["rows"]) for x in ocr[i][1]] if path == "heavy" else []
                else: pred = digital
                row["teds"] = float(np.mean([max([teds(p, g) for p in pred], default=0.0) for g in gt]))
                row["cell_f1"] = float(np.mean([max([cell_f1(p, g) for p in pred], default=0.0) for g in gt]))
            rows.append(row)
        if i % 50 == 0: print(f"{i}/{len(units)} pages", flush=True)
    df = pd.DataFrame(rows); df.to_csv(T / "extraction_quality_pages.csv", index=False)
    agg = df.groupby(["kind", "path"]).agg(pages=("doc", "size"), parse_f1=("parse_f1", "mean"), cer=("cer", "mean"), wer=("wer", "mean"),
                                           teds=("teds", "mean"), cell_f1=("cell_f1", "mean")).reset_index()
    sc = df[df.kind.str.startswith("scan")].copy(); sc["kind"] = sc.kind + np.where(sc.poor_scan == True, " (poor 100 dpi)", " (normal 150 dpi)")
    agg2 = sc.groupby(["kind", "path"]).agg(pages=("doc", "size"), parse_f1=("parse_f1", "mean"), cer=("cer", "mean"), wer=("wer", "mean"),
                                            teds=("teds", "mean"), cell_f1=("cell_f1", "mean")).reset_index()
    allp = df.groupby("path").agg(pages=("doc", "size"), parse_f1=("parse_f1", "mean"), cer=("cer", "mean"), wer=("wer", "mean"), teds=("teds", "mean"), cell_f1=("cell_f1", "mean")).reset_index()
    allp.insert(0, "kind", "ALL")
    out = pd.concat([agg, agg2, allp], ignore_index=True); out.to_csv(T / "extraction_quality.csv", index=False)
    pd.set_option("display.width", 200); print(out.round(3).to_string(index=False))


if __name__ == "__main__": main()
