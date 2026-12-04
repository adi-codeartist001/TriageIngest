"""Update an existing extraction cache without redoing everything.

1) After a change to digital-table extraction, update the cache IN PLACE (only pages whose table result changed are re-read):
     python scripts/refresh_cache.py real_cal real_test              (add --dry-run to only count them)

2) Build a VARIANT cache for an experiment (the base cache.pkl is never touched):
     python scripts/refresh_cache.py real_cal real_test --variant guard --opts guard --scope digital
   Starting from cache.pkl it re-extracts, with the options switched on, only the pages in scope and writes cache_guard.pkl.
     --scope digital : pages with a text layer in which a table is detected
     --scope scan    : pages without a text layer (OCR pages)
     --scope all     : both
   Then evaluate it with  python scripts/real_eval.py --variant guard  and compare with scripts/compare_runs.py.
Run it on the SAME machine you use for real_eval.py, so the new timings are comparable with the cached ones.
The old cache is copied once to cache_before_refresh.pkl (mode 1)."""
import sys, json, pickle, pathlib, shutil, time, argparse
import pipeline as P


def load_units(split):
    D = pathlib.Path("data") / split; m = json.load(open(D / "manifest.json"))
    return D, [dict(id=f"{p['doc']}#{p['page']}", path=str(D / p["doc"]), doc=p["doc"], page=p["page"], kind=p["kind"], qids=p["qids"]) for p in m["pages"]]


def refresh_in_place(split, dry):
    D, units = load_units(split); f = D / "cache.pkl"
    if not f.exists(): print(split, ": no cache.pkl, nothing to refresh (run real_eval.py)"); return
    res = pickle.load(open(f, "rb")); has_text = P.FEATS.index("has_text"); t0 = time.time(); changed = []
    for u, r in zip(units, res):
        if u["path"].endswith(".csv") or not r["feats"][has_text]: continue
        pg = P._doc(u["path"])[u["page"]]; new = [rows for _, _, rows in P.pdf_tables(pg, pg.get_text("words"))]
        old = [t["rows"] for t in r["res"]["heavy"]["tables"]]
        if new != old:
            changed.append((u["id"], sum(map(len, old)), sum(map(len, new))))
            if not dry:
                for path in ("medium", "heavy"): r["res"][path] = P.extract(u, path)
    print(f"{split}: {len(changed)} of {len(units)} pages have a different table result" + (" (dry run, nothing written)" if dry else f" and were re-extracted in {time.time() - t0:.0f}s"))
    for pid, a, b in changed[:12]: print(f"   {pid}: table rows kept {a} -> {b}")
    if changed and not dry:
        bak = D / "cache_before_refresh.pkl"
        if not bak.exists(): shutil.copy(f, bak)
        pickle.dump(res, open(f, "wb"))


def build_variant(split, variant, opts, scope, limit_s):
    D, units = load_units(split); out = D / f"cache_{variant}.pkl"; part = D / f"cache_{variant}.partial.pkl"
    base = pickle.load(open(D / "cache.pkl", "rb")); has_text = P.FEATS.index("has_text"); P.OPTS |= set(opts)
    state = pickle.load(open(part, "rb")) if part.exists() else {}; t0 = time.time(); todo = 0; done = 0
    for i, (u, r) in enumerate(zip(units, base)):
        if u["path"].endswith(".csv"): continue
        digital_text = bool(r["feats"][has_text])
        if digital_text and scope in ("digital", "all"):
            pg = P._doc(u["path"])[u["page"]]
            if not P.pdf_tables(pg, pg.get_text("words")): continue
        elif (not digital_text) and scope in ("scan", "all"): pass
        else: continue
        todo += 1
        if i in state: done += 1; continue
        if time.time() - t0 > limit_s: continue
        state[i] = {p: P.extract(u, p) for p in P.PATHS}; done += 1
    pickle.dump(state, open(part, "wb"))
    if done < todo: print(f"{split}: {done}/{todo} pages re-extracted for variant '{variant}' so far; run the same command again to continue"); return False
    new = []
    for i, r in enumerate(base):
        r2 = dict(r); r2["res"] = dict(r["res"])
        if i in state: r2["res"] = state[i]
        new.append(r2)
    pickle.dump(new, open(out, "wb")); print(f"{split}: variant '{variant}' ({','.join(opts)}) written to {out}: {todo} pages re-extracted of {len(units)}"); return True


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("splits", nargs="+"); ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--variant"); ap.add_argument("--opts", default=""); ap.add_argument("--scope", default="digital", choices=["digital", "scan", "all"])
    ap.add_argument("--seconds", type=float, default=1e9, help="stop after this many seconds and resume on the next run (for short command limits)")
    a = ap.parse_args()
    for s in a.splits:
        if a.variant: build_variant(s, a.variant, [o for o in a.opts.split(",") if o], a.scope, a.seconds)
        else: refresh_in_place(s, a.dry_run)
