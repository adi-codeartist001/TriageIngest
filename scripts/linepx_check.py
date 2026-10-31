"""Does a longer rule-detection run length (LINE_PX) protect large fonts without hurting scanned-table / scanned-text recovery?"""
import json, pathlib, sys
import pipeline as P
D = pathlib.Path("data/test"); m = json.load(open(D / "manifest.json")); qa = {q["id"]: q for q in m["qa"]}
units = [dict(id=f"{p['doc']}#{p['page']}", path=str(D / p["doc"]), page=p["page"], kind=p["kind"], qids=p["qids"]) for p in m["pages"] if p["kind"] in ("scan_text", "scan_table")]
for px in (40, 100):
    P.LINE_PX = px; hit = {"scan_text": [0, 0], "scan_table": [0, 0]}
    for u in units:
        r = P.extract(u, "heavy"); h = P.local_hits(r, [qa[i] for i in u["qids"]]); hit[u["kind"]][0] += sum(h); hit[u["kind"]][1] += len(h)
    print("LINE_PX", px, {k: f"{v[0]}/{v[1]} = {v[0] / v[1]:.3f}" for k, v in hit.items()}, flush=True)
