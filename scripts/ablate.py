"""Retriever ablation on a FIXED extraction (heavy everywhere), so only the index signals vary.
Choose the production fusion on the calibration split, then report the same variants on the held-out test split."""
import numpy as np, pandas as pd, time
import pipeline as P, run_bench as R

VARIANTS = [("bm25", ("bm25",)), ("tfidf", ("tfidf",)), ("dense (LSA)" if P.dense_encoder() == "lsa" else "dense (MiniLM)", ("dense",)), ("graph (PPR)", ("graph",)),
            ("bm25+tfidf", ("bm25", "tfidf")), ("bm25+tfidf+dense", ("bm25", "tfidf", "dense")), ("bm25+tfidf+graph", ("bm25", "tfidf", "graph")),
            ("all four", P.ALL_USE), ("dense+graph", ("dense", "graph"))]


def run(split):
    d = R.load(split); n = len(d["units"]); chunks, tables = [], []
    for r in d["res"]: c = r["res"]["heavy"]; chunks += c["chunks"]; tables += c["tables"]
    t = time.time(); idx = P.Index(chunks, tables); print(split, "index built", round(time.time() - t, 1), "s;", len(chunks), "chunks;", len(idx.vocab), "graph entities", flush=True)
    sql = {q["id"]: idx.sql.lookup(q["q"]) == q["gold"] for q in d["qa"].values()}
    rel = {q["id"]: np.array([P.ev(c, q) for c in chunks]) for q in d["qa"].values()}; rows = []
    for name, use in VARIANTS:
        rec = hyb = mrr = ndcg = 0
        for q in d["qa"].values():
            top = idx.rank(q["q"], 10, use); hit = rel[q["id"]][top] if top else np.array([], dtype=bool)
            r5 = bool(hit[:5].any()); rec += r5; hyb += r5 or sql[q["id"]]
            if hit.any(): mrr += 1 / (1 + int(np.argmax(hit)))
            Rtot = int(rel[q["id"]].sum()); ideal = sum(1 / np.log2(i + 2) for i in range(min(Rtot, 10)))
            ndcg += (sum(1 / np.log2(i + 2) for i in np.where(hit)[0]) / ideal) if ideal else 0
        m = len(d["qa"]); rows.append(dict(split=split, variant=name, recall5=rec / m, recall5_plus_sql=hyb / m, mrr10=mrr / m, ndcg10=ndcg / m)); print(rows[-1], flush=True)
    return rows


if __name__ == "__main__":
    df = pd.DataFrame(run("cal") + run("test")); df.to_csv("ablation.csv", index=False)
    print(df.pivot(index="variant", columns="split", values=["recall5", "mrr10", "ndcg10"]).round(3).to_string())