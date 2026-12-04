"""Command-line tool: budgeted, page-routed ingestion of a folder of mixed files (PDF, scanned PDF, PNG/JPG/TIFF images,
CSV, TSV, XLSX, DOCX, TXT, MD), and querying of the resulting store (optionally with an LLM-generated answer).

  python rag_ingest.py train                                  # fit the router on data/cal (once; writes router.pkl)
  python rag_ingest.py ingest ./docs --budget 0.3 --out store # route every page under 30 % of the full-heavy extra cost
  python rag_ingest.py query store "In Table T1214, what is the Revenue of Mikuseabad?" -k 5
"""
import argparse, json, pathlib, pickle, time, collections
import numpy as np
import pipeline as P
from router import LearnedRouter, plan


def build_units(folder):
    """format detection: one routable unit per PDF page / image / spreadsheet sheet / CSV / TXT / MD / TSV / DOCX file"""
    units = []
    for f in sorted(pathlib.Path(folder).rglob("*")):
        if f.is_file() and f.suffix.lower() in P.SUPPORTED_EXT and not f.name.startswith(("~$", ".")):
            for p in range(P.n_units(str(f))): units.append(dict(path=str(f), page=p, id=f"{f.name}#{p}"))
    return units


def get_router(path="router.pkl"):
    if pathlib.Path(path).exists(): return pickle.load(open(path, "rb"))
    import run_bench as R
    cal = R.load("cal"); rt = LearnedRouter().fit(cal["X"], cal["G"], cal["S"]); pickle.dump(rt, open(path, "wb")); return rt


def choose(feats, router, budget_frac):
    """levels under a budget expressed as a fraction of the predicted extra cost of running heavy everywhere"""
    G, C = router.predict(np.asarray(feats)); B = budget_frac * float((C[:, 2] - C[:, 0]).sum())
    return plan(G, C, B), G, C


def ingest(folder, budget, out, router=None):
    units = build_units(folder)
    if not units: raise SystemExit(f"no supported files ({', '.join(P.SUPPORTED_EXT)}) found in {folder}")
    router = router or get_router(); t0 = time.perf_counter(); prof = [P.profile(u) for u in units]; lv, G, C = choose([p[0] for p in prof], router, budget)
    chunks, tables, log = [], [], []
    for u, l, g, c in zip(units, lv, G, C):
        r = P.extract(u, P.PATHS[l]); chunks += r["chunks"]; tables += r["tables"]
        log.append(dict(page=u["id"], path=P.PATHS[l], predicted_gain_heavy=round(float(g[2]), 2), predicted_cost_heavy_s=round(float(c[2]), 3), actual_cost_s=round(r["sec"], 3), chunks=len(r["chunks"])))
    out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)
    json.dump(chunks, open(out / "chunks.json", "w")); json.dump(tables, open(out / "tables.json", "w")); json.dump(log, open(out / "routing.json", "w"), indent=1)
    mix = collections.Counter(x["path"] for x in log); total = time.perf_counter() - t0
    print(f"{len(units)} pages -> {dict(mix)}; {len(chunks)} chunks, {len(tables)} tables; {total:.1f}s (profiling {sum(p[1] for p in prof):.2f}s); report: {out / 'routing.json'}")
    return log


def query(store, q, k=5, llm=False):
    store = pathlib.Path(store); chunks = json.load(open(store / "chunks.json")); tables = json.load(open(store / "tables.json"))
    idx = P.Index(chunks, tables, dense=False); sql = idx.sql.lookup(q); top = idx.search(q, k)
    if sql is not None: print(f"[table store] {sql}")
    for i, c in enumerate(top, 1): print(f"{i}. {c[:240]}")
    if llm:   # full RAG: retrieved chunks + SQL value -> Groq LLM (key in .env)
        import generate as GEN
        g = GEN.GroqLLM(cache_path=store / "llm_cache.jsonl", verbose=False); a = GEN.answer(g, q, top, sql)
        print(f"\n[answer, {g.model}] {a}   (grounded in retrieved context: {GEN.grounded(a, top, sql) if not GEN.abstained(a) else 'n/a'})")
        return a


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("train"); a = sp.add_parser("ingest"); a.add_argument("folder"); a.add_argument("--budget", type=float, default=0.3); a.add_argument("--out", default="store")
    b = sp.add_parser("query"); b.add_argument("store"); b.add_argument("question"); b.add_argument("-k", type=int, default=5)
    b.add_argument("--llm", action="store_true", help="also generate the answer with the Groq LLM (GROQ_API_KEY in .env)")
    args = ap.parse_args()
    if args.cmd == "train": pathlib.Path("router.pkl").unlink(missing_ok=True); get_router(); print("router.pkl written")
    elif args.cmd == "ingest": ingest(args.folder, args.budget, args.out)
    else: query(args.store, args.question, args.k, args.llm)
