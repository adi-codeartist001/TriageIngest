"""Retrieval-only evaluation with the extraction held FIXED (every page read by the heavy path), so only chunking / indexing changes.
  python scripts/retrieval_eval.py --name base
  python scripts/retrieval_eval.py --name headprefix --opts headprefix
  python scripts/retrieval_eval.py --name caption --opts caption --variant caption      # needs cache_caption.pkl (refresh_cache.py --variant caption ...)
  python scripts/retrieval_eval.py --name minilm --use bm25,tfidf,graph,dense --embedder minilm
Writes results/retrieval/<name>.csv (one row per question: rank of the first correct chunk) and prints hit@k.
  python scripts/retrieval_eval.py --compare base headprefix      # paired bootstrap over documents of hit@1/3/5/10, MRR"""
import argparse, os, pathlib, sys, time
import numpy as np, pandas as pd
import pipeline as P, run_bench as R, real_data as RD
from compare_runs import paired_ci

KS = (1, 3, 5, 10); OUT = pathlib.Path("results/retrieval")


def run(a):
    RD.install_real_evidence(); P.OPTS.update(o for o in a.opts.split(",") if o)
    if a.variant: os.environ["TRIAGE_VARIANT"] = a.variant
    if a.embedder: os.environ["RAG_EMBEDDER"] = a.embedder
    use = tuple(a.use.split(",")); rows = []; t_idx = 0.0
    for sp in a.splits.split(","):
        d = R.load(f"{a.tag}_{sp}"); chunks, tables = [], []
        for r in d["res"]: c = r["res"]["heavy"]; chunks += c["chunks"]; tables += c["tables"]
        t0 = time.time(); idx = P.Index(chunks, tables, dense="dense" in use); t_idx += time.time() - t0
        for q in d["qa"].values():
            top = idx.search(q["q"], 10, use); first = next((i + 1 for i, c in enumerate(top) if P.ev(c, q)), 0)
            rows.append(dict(split=sp, qid=q["id"], doc=q["doc"], evidence_type=q["kind"], first_rank=first))
    df = pd.DataFrame(rows); OUT.mkdir(parents=True, exist_ok=True); df.to_csv(OUT / f"{a.name}.csv", index=False); show(df, a.name); print(f"index build time (incl. embedding all dev chunks): {t_idx:.1f}s")


def metrics(df):
    m = {f"hit@{k}": ((df.first_rank > 0) & (df.first_rank <= k)).astype(float) for k in KS}
    m["mrr10"] = np.where(df.first_rank > 0, 1 / df.first_rank.clip(lower=1), 0.0); return m


def show(df, name):
    print(f"{name}: {len(df)} questions | " + " ".join(f"{k}={v.mean():.3f}" for k, v in metrics(df).items()))


def compare(a, b):
    A, B = pd.read_csv(OUT / f"{a}.csv"), pd.read_csv(OUT / f"{b}.csv")
    assert (A.qid.values == B.qid.values).all(), "different questions"; ma, mb = metrics(A), metrics(B); rows = []
    for k in ma:
        diff = mb[k] - ma[k]; lo, hi = paired_ci(np.asarray(diff, float), A.doc.values)
        rows.append(dict(metric=k, A=ma[k].mean(), B=mb[k].mean(), change=diff.mean(), ci_low=lo, ci_high=hi, significant="YES" if lo > 0 or hi < 0 else "no"))
    print(f"A={a}  B={b}  ({len(A)} questions)\n" + pd.DataFrame(rows).round(3).to_string(index=False)); return pd.DataFrame(rows)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--name"); ap.add_argument("--tag", default="real"); ap.add_argument("--splits", default="cal,test")
    ap.add_argument("--opts", default=""); ap.add_argument("--variant", default=""); ap.add_argument("--use", default="bm25,tfidf,graph"); ap.add_argument("--embedder", default="")
    ap.add_argument("--compare", nargs=2)
    a = ap.parse_args()
    if a.compare: compare(*a.compare)
    else: run(a)
