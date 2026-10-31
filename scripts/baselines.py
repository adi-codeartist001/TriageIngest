"""Off-the-shelf parser baseline: pymupdf4llm (layout-aware markdown, built-in adaptive Tesseract OCR) applied UNIFORMLY to every page,
chunked the standard way (120-word windows, no table-header repetition, no SQL store), same index and same metric as our pipeline.
CSV files are read as text (the tool does not parse them). Costs measured with the same 2-process pool as our own extraction."""
import os, sys, io, json, time, pathlib, pickle, contextlib
os.environ.setdefault("OMP_THREAD_LIMIT", "1")
import numpy as np, pandas as pd
from multiprocessing import Pool
import pipeline as P

_docs = {}


def extract(u):
    t0 = time.perf_counter(); name = pathlib.Path(u["path"]).name; prefix = f"[{name} p{u['page'] + 1}] "
    if u["path"].endswith(".csv"):
        txt = pathlib.Path(u["path"]).read_text().replace(",", " ")
    else:
        import pymupdf, pymupdf4llm
        d = _docs.setdefault(u["path"], pymupdf.open(u["path"]))
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            txt = pymupdf4llm.to_markdown(d, pages=[u["page"]], show_progress=False)
    return dict(id=u["id"], chunks=[prefix + c for c in P.chunk_text(txt)], sec=time.perf_counter() - t0)


def run(split):
    D = pathlib.Path("data") / split; m = json.load(open(D / "manifest.json")); qa = {q["id"]: q for q in m["qa"]}
    units = [dict(id=f"{p['doc']}#{p['page']}", path=str(D / p["doc"]), page=p["page"], kind=p["kind"], qids=p["qids"]) for p in m["pages"]]
    cf = D / "cache_p4llm.pkl"
    if cf.exists(): res = pickle.load(open(cf, "rb"))
    else:
        with Pool(2) as pool: res = pool.map(extract, units, chunksize=6)
        pickle.dump(res, open(cf, "wb"))
    chunks = [c for r in res for c in r["chunks"]]; idx = P.Index(chunks, [], dense=False); per = {}; tot = 0
    for u in units:
        for qid in u["qids"]:
            q = qa[qid]; h = int(any(P.ev(c, q) for c in idx.search(q["q"], 5))); per.setdefault(u["kind"], []).append(h); tot += h
    n = sum(len(v) for v in per.values()); out = dict(split=split, recall=tot / n, sec=sum(r["sec"] for r in res), **{f"recall_{k}": float(np.mean(v)) for k, v in per.items()})
    print(out, flush=True); return out


if __name__ == "__main__":
    rows = [run(s) for s in sys.argv[1:]]; pd.DataFrame(rows).to_csv("baseline_pymupdf4llm.csv", index=False)
