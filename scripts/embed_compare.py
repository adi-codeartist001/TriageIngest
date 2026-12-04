"""Neural vs statistical dense retrieval: all-MiniLM-L6-v2 (sentence-transformers) vs LSA (TF-IDF + SVD), alone and
fused with the production retriever (BM25 + TF-IDF + entity graph, RRF), on a FIXED extraction (heavy everywhere), so only
the index signals differ. Same metrics as ablate.py (recall@5, recall@5 + SQL, MRR@10, nDCG@10), on cal and test.
Chunk embeddings are cached in data/<split>/emb_minilm.npy (resumable in batches: EMB_SECONDS=150 for short time limits).
  PYTHONPATH=src:scripts python scripts/embed_compare.py        -> results/tables/embedding_comparison.csv"""
import os, sys, time, pathlib
import numpy as np, pandas as pd
import pipeline as P, run_bench as R

BUDGET = float(os.environ.get("EMB_SECONDS", "1e9")); T0 = time.time()
VARIANTS = [("dense LSA", "lsa", ("dense",)), ("dense MiniLM", "minilm", ("dense",)), ("bm25+tfidf+graph (production)", "lsa", ("bm25", "tfidf", "graph")),
            ("production + LSA", "lsa", ("bm25", "tfidf", "graph", "dense")), ("production + MiniLM", "minilm", ("bm25", "tfidf", "graph", "dense"))]
_M = {}


def model():
    if "m" not in _M:
        from sentence_transformers import SentenceTransformer
        _M["m"] = SentenceTransformer("all-MiniLM-L6-v2")
    return _M["m"]


def embeddings(split, chunks):
    f = pathlib.Path("data") / split / "emb_minilm.npy"; part = pathlib.Path("data") / split / "emb_minilm_part.npy"
    if f.exists(): return np.load(f)
    done = np.load(part) if part.exists() else np.zeros((0, 384), dtype=np.float32)
    for s in range(len(done), len(chunks), 256):
        if time.time() - T0 > BUDGET: np.save(part, done); return None
        done = np.vstack([done, model().encode(chunks[s:s + 256], batch_size=64)]); np.save(part, done)
    np.save(f, done)
    try: part.unlink(missing_ok=True)
    except OSError: pass
    return done


def run(split):
    d = R.load(split); chunks, tables = [], []
    for r in d["res"]: c = r["res"]["heavy"]; chunks += c["chunks"]; tables += c["tables"]
    Z = embeddings(split, chunks)
    if Z is None: print(f"{split}: embeddings partly cached, re-run to continue"); return None
    os.environ["RAG_EMBEDDER"] = "lsa"; idx_lsa = P.Index(chunks, tables)
    idx_nn = P.Index(chunks, tables, dense=False); idx_nn.Z = P._l2(Z); idx_nn.st = model()
    sql = {q["id"]: idx_lsa.sql.lookup(q["q"]) == q["gold"] for q in d["qa"].values()}
    rel = {q["id"]: np.array([P.ev(c, q) for c in chunks]) for q in d["qa"].values()}; rows = []
    for name, enc, use in VARIANTS:
        os.environ["RAG_EMBEDDER"] = enc; idx = idx_nn if enc == "minilm" else idx_lsa; rec = hyb = mrr = ndcg = 0; t = time.time()
        for q in d["qa"].values():
            top = idx.rank(q["q"], 10, use); hit = rel[q["id"]][top] if top else np.array([], dtype=bool)
            r5 = bool(hit[:5].any()); rec += r5; hyb += r5 or sql[q["id"]]
            if hit.any(): mrr += 1 / (1 + int(np.argmax(hit)))
            ideal = sum(1 / np.log2(i + 2) for i in range(min(int(rel[q["id"]].sum()), 10)))
            ndcg += (sum(1 / np.log2(i + 2) for i in np.where(hit)[0]) / ideal) if ideal else 0
        m = len(d["qa"]); rows.append(dict(split=split, variant=name, recall5=rec / m, recall5_plus_sql=hyb / m, mrr10=mrr / m, ndcg10=ndcg / m, query_sec=(time.time() - t) / m))
        print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in rows[-1].items()}, flush=True)
    return rows


if __name__ == "__main__":   # optional args: splits to run now (default cal test); finished splits are kept in a per-split csv
    for s in (sys.argv[1:] or ["cal", "test"]):
        f = pathlib.Path(f"results/tables/embedding_comparison_{s}.csv")
        if f.exists(): continue
        r = run(s)
        if r is None: sys.exit(0)
        pd.DataFrame(r).to_csv(f, index=False)
    parts = [pathlib.Path(f"results/tables/embedding_comparison_{s}.csv") for s in ("cal", "test")]
    if all(p.exists() for p in parts):
        df = pd.concat([pd.read_csv(p) for p in parts]); df.to_csv("results/tables/embedding_comparison.csv", index=False)
        print(df.pivot(index="variant", columns="split", values=["recall5", "mrr10", "ndcg10"]).round(3).to_string())
