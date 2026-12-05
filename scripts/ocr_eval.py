"""Does a scan-OCR switch read the page better?  Compares the HEAVY reading of every scanned page (no text layer) in two caches against the
true page text (word-set F1), paired bootstrap over documents.
  python scripts/ocr_eval.py --variants ocr300 deskew          # needs data/real_{cal,test}/cache_<variant>.pkl (refresh_cache.py --scope scan)"""
import argparse, json, pathlib, pickle
import numpy as np, pandas as pd
import pipeline as P
from real_eval import toks, f1_set, strip
from compare_runs import paired_ci


def page_f1(tag, variant):
    rows = []
    for sp in ("cal", "test"):
        D = pathlib.Path("data") / f"{tag}_{sp}"; truth = {(t["doc"], t["page"]): t["text"] for t in json.load(open(D / "truth.json"))}
        m = json.load(open(D / "manifest.json")); base = pickle.load(open(D / "cache.pkl", "rb")); var = pickle.load(open(D / (f"cache_{variant}.pkl"), "rb"))
        for pg, b, v in zip(m["pages"], base, var):
            if b["feats"][P.FEATS.index("has_text")]: continue
            t = truth.get((pg["doc"], pg["page"]))
            if not t: continue
            f = lambda r: f1_set(toks(" ".join(strip(c) for c in r["res"]["heavy"]["chunks"])), toks(t))
            rows.append(dict(split=sp, doc=pg["doc"], page=pg["page"], f1_base=f(b), f1_var=f(v), sec_base=b["res"]["heavy"]["sec"], sec_var=v["res"]["heavy"]["sec"]))
    return pd.DataFrame(rows).dropna()


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--tag", default="real"); ap.add_argument("--variants", nargs="+"); a = ap.parse_args(); out = []
    for v in a.variants:
        d = page_f1(a.tag, v); diff = (d.f1_var - d.f1_base).to_numpy(); lo, hi = paired_ci(diff, d.doc.values)
        out.append(dict(variant=v, scan_pages=len(d), parse_f1_base=d.f1_base.mean(), parse_f1_var=d.f1_var.mean(), change=diff.mean(), ci_low=lo, ci_high=hi,
                        significant="YES" if lo > 0 or hi < 0 else "no", heavy_sec_base=d.sec_base.sum(), heavy_sec_var=d.sec_var.sum()))
    print(pd.DataFrame(out).round(3).to_string(index=False))
