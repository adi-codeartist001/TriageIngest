"""Extraction run for the ACL version of the paper. Same P.process() as the paper run (src/ is not modified), but the
OCR text produced inside the heavy path is also kept, so later analyses can re-chunk heavy output without re-running OCR.
For scanned-table pages it also runs OCR once more WITHOUT table-rule removal (outside the timed extraction), for the
rule-removal ablation. Resumable in batches because the sandbox has a short per-command time limit.

usage (repo root):
  PYTHONPATH=src:scripts python paper/acl/scripts/extract_with_ocr_log.py <split> <workdir> [seconds_budget] [kinds]
  kinds = "all" (default: every page, all three paths) or "scan_table_only" (only the two OCR variants on scanned tables)
"""
import sys, json, time, pickle, pathlib
from multiprocessing import Pool
import pipeline as P

BATCH = 24
_ORIG_OCR = P.ocr


def _proc_all(u):
    log = {}

    def ocr_wrap(pg, psm, clean):
        t = _ORIG_OCR(pg, psm, clean); log[(psm, clean)] = t; return t

    P.ocr = ocr_wrap
    try:
        r = P.process(u)
    finally:
        P.ocr = _ORIG_OCR
    if u["kind"] == "scan_table":                       # ablation: same OCR call without rule removal (not timed)
        log[(6, False)] = _ORIG_OCR(P._doc(u["path"])[u["page"]], 6, False)
    r["ocr"] = log
    return r


def _proc_scan_table(u):
    pg = P._doc(u["path"])[u["page"]]
    return dict(id=u["id"], ocr={(6, True): _ORIG_OCR(pg, 6, True), (6, False): _ORIG_OCR(pg, 6, False)})


def units_of(split):
    D = pathlib.Path("data") / split; m = json.load(open(D / "manifest.json"))
    return [dict(id=f"{p['doc']}#{p['page']}", path=str(D / p["doc"]), doc=p["doc"], page=p["page"], kind=p["kind"], qids=p["qids"]) for p in m["pages"]]


def main(split, work, budget, kinds):
    units = units_of(split); fn = _proc_all
    if kinds == "scan_table_only": units = [u for u in units if u["kind"] == "scan_table"]; fn = _proc_scan_table
    out = pathlib.Path(work) / f"{split}_{kinds}.pkl"
    if out.exists(): print(out, "already complete"); return
    part = pathlib.Path(work) / f"partial_{split}_{kinds}"; part.mkdir(parents=True, exist_ok=True)
    t0 = time.time(); nb = (len(units) + BATCH - 1) // BATCH
    with Pool(2) as pool:
        for b in range(nb):
            f = part / f"b{b:03d}.pkl"
            if f.exists(): continue
            if time.time() - t0 > budget: break
            pickle.dump(pool.map(fn, units[b * BATCH:(b + 1) * BATCH], chunksize=6), open(f, "wb"))
    done = sorted(part.glob("b*.pkl"))
    if len(done) == nb:
        res = [r for f in done for r in pickle.load(open(f, "rb"))]; assert [r["id"] for r in res] == [u["id"] for u in units]
        pickle.dump(res, open(out, "wb")); print(split, kinds, "COMPLETE", len(res), "pages", round(time.time() - t0), "s")
    else:
        print(split, kinds, f"{len(done)}/{nb} batches", round(time.time() - t0), "s")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 140, sys.argv[4] if len(sys.argv) > 4 else "all")
