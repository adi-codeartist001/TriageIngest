"""Synthetic regression check: re-extract the table / mixed / csv pages of data/test with the CURRENT options (TRIAGE_OPTS) on the
medium and heavy paths and compare the chunks and tables with data/test/cache.pkl. Expect: 256 page extractions, 0 differences.
  TRIAGE_OPTS=guard python scripts/synth_check.py"""
import json, pathlib, pickle, sys
import pipeline as P

D = pathlib.Path("data/test"); m = json.load(open(D / "manifest.json")); cache = {r["id"]: r for r in pickle.load(open(D / "cache.pkl", "rb"))}
n = diff = 0
for p in m["pages"]:
    if p["kind"] not in ("table", "mixed", "csv"): continue
    u = dict(id=f"{p['doc']}#{p['page']}", path=str(D / p["doc"]), doc=p["doc"], page=p["page"], kind=p["kind"], qids=p["qids"])
    for path in ("medium", "heavy"):
        r = P.extract(u, path); old = cache[u["id"]]["res"][path]; n += 1
        if r["chunks"] != old["chunks"] or r["tables"] != old["tables"]: diff += 1; print("DIFF", u["id"], path)
print(f"opts={sorted(P.OPTS)} | {n} page extractions, {diff} differences")
sys.exit(1 if diff else 0)
