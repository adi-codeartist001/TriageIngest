"""Resumable driver for scripts/baselines.py (pymupdf4llm everywhere): same extract() function, same 2-process pool,
batched so it fits short command time limits; writes data/<split>/cache_p4llm.pkl exactly as baselines.run() expects,
then scores it with baselines.run().  usage: PYTHONPATH=src:scripts python paper/baseline_resumable.py <split> [seconds]"""
import sys, json, time, pickle, pathlib
from multiprocessing import Pool
import baselines as B

BATCH = 24

def main(split, budget):
    D = pathlib.Path("data") / split; cf = D / "cache_p4llm.pkl"
    if not cf.exists():
        m = json.load(open(D / "manifest.json"))
        units = [dict(id=f"{p['doc']}#{p['page']}", path=str(D / p["doc"]), page=p["page"], kind=p["kind"], qids=p["qids"]) for p in m["pages"]]
        part = D / "partial_p4llm"; part.mkdir(exist_ok=True); t0 = time.time(); nb = (len(units) + BATCH - 1) // BATCH
        with Pool(2) as pool:
            for b in range(nb):
                f = part / f"b{b:03d}.pkl"
                if f.exists(): continue
                if time.time() - t0 > budget: break
                pickle.dump(pool.map(B.extract, units[b * BATCH:(b + 1) * BATCH], chunksize=6), open(f, "wb"))
        done = sorted(part.glob("b*.pkl"))
        if len(done) < nb: print(split, f"{len(done)}/{nb} batches", round(time.time() - t0), "s"); return
        res = [r for f in done for r in pickle.load(open(f, "rb"))]; assert [r["id"] for r in res] == [u["id"] for u in units]; pickle.dump(res, open(cf, "wb"))
    out = B.run(split); pathlib.Path("paper/results/p4llm").mkdir(parents=True, exist_ok=True); json.dump(out, open(f"paper/results/p4llm/{split}.json", "w"), indent=1)

if __name__ == "__main__": main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 130)
