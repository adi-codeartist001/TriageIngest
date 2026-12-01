"""scripts/linepx_check.py for one LINE_PX value, with the same 2-process pool as extraction (fits a short command limit).
usage: PYTHONPATH=src:scripts python paper/linepx_one.py <px>"""
import sys, json, pathlib
from multiprocessing import Pool
import pipeline as P

def work(args):
    px, u = args; P.LINE_PX = px; return u["kind"], P.extract(u, "heavy")

if __name__ == "__main__":
    px = int(sys.argv[1]); D = pathlib.Path("data/test"); m = json.load(open(D / "manifest.json")); qa = {q["id"]: q for q in m["qa"]}
    units = [dict(id=f"{p['doc']}#{p['page']}", path=str(D / p["doc"]), page=p["page"], kind=p["kind"], qids=p["qids"]) for p in m["pages"] if p["kind"] in ("scan_text", "scan_table")]
    with Pool(2) as pool: res = pool.map(work, [(px, u) for u in units], chunksize=4)
    hit = {"scan_text": [0, 0], "scan_table": [0, 0]}
    for u, (k, r) in zip(units, res): h = P.local_hits(r, [qa[i] for i in u["qids"]]); hit[k][0] += sum(h); hit[k][1] += len(h)
    out = {k: dict(hits=v[0], n=v[1], recall=v[0] / v[1]) for k, v in hit.items()}; print("LINE_PX", px, out)
    pathlib.Path("paper/results/linepx").mkdir(parents=True, exist_ok=True); json.dump(out, open(f"paper/results/linepx/px{px}.json", "w"), indent=1)
