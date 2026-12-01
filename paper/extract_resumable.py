"""Resumable version of run_bench.load()'s extraction step, for environments with a short per-command time limit.
Processes pages in batches with the same 2-process pool and the same P.process() function, saves each batch, and when
every batch exists writes data/<split>/cache.pkl in exactly the format run_bench.load() reads.
usage (repo root): PYTHONPATH=src:scripts python paper/extract_resumable.py <split> [seconds_budget]"""
import sys, json, time, pickle, pathlib
from multiprocessing import Pool
import pipeline as P

BATCH = 24

def main(split, budget):
    D = pathlib.Path("data") / split; m = json.load(open(D / "manifest.json"))
    units = [dict(id=f"{p['doc']}#{p['page']}", path=str(D / p["doc"]), doc=p["doc"], page=p["page"], kind=p["kind"], qids=p["qids"]) for p in m["pages"]]
    if (D / "cache.pkl").exists(): print(split, "cache.pkl already present"); return
    part = D / "partial"; part.mkdir(exist_ok=True); t0 = time.time(); nb = (len(units) + BATCH - 1) // BATCH
    with Pool(2) as pool:
        for b in range(nb):
            f = part / f"b{b:03d}.pkl"
            if f.exists(): continue
            if time.time() - t0 > budget: break
            res = pool.map(P.process, units[b * BATCH:(b + 1) * BATCH], chunksize=6); pickle.dump(res, open(f, "wb"))
    done = sorted(part.glob("b*.pkl"))
    if len(done) == nb:
        res = [r for f in done for r in pickle.load(open(f, "rb"))]; assert [r["id"] for r in res] == [u["id"] for u in units]
        pickle.dump(res, open(D / "cache.pkl", "wb")); print(split, "COMPLETE", len(res), "pages")
    else: print(split, f"{len(done)}/{nb} batches done", round(time.time() - t0), "s")

if __name__ == "__main__": main(sys.argv[1], float(sys.argv[2]) if len(sys.argv) > 2 else 120)
