"""New analyses for the ACL version of the paper. Uses the unmodified code in src/ and scripts/; variants are made by
temporarily swapping single functions (monkeypatching), never by editing src/.

usage (repo root):  PYTHONPATH=src:scripts python paper/acl/scripts/acl_analyses.py <step> <workdir>
steps:
  check      reproduce the paper's test-split numbers from the new extraction cache (sanity check)
  case       case study: how the corpus-level plan at beta = 30% routes the most varied test document
  rules      table-rule removal on/off before OCR, scanned-table pages of the cal + test splits
  errors     error analysis of scanned-table questions the heavy path still misses
  cells      rebuilt cell text vs PyMuPDF's own cell text, digital-table pages (cal + test)
  chunks     rows per chunk (1, 4, 8, 16) in the heavy path; heavy-everywhere and routed beta = 30%
  floor      noise floor of the planner (0 vs 0.1 questions) at equal budget
Every step writes paper/acl/results/<step>.json.
"""
import sys, json, pickle, pathlib, collections, re, time
import numpy as np
import pymupdf
import pipeline as P, run_bench as R, multiseed as M
from router import plan

OUT = pathlib.Path("paper/acl/results"); OUT.mkdir(parents=True, exist_ok=True)
PAPER = pathlib.Path("paper/results")
F = {k: i for i, k in enumerate(P.FEATS)}


def load_split(split, work):
    """same dict as run_bench.load(), built from the new cache instead of data/<split>/cache.pkl"""
    D = pathlib.Path("data") / split; m = json.load(open(D / "manifest.json")); qa = {q["id"]: q for q in m["qa"]}
    units = [dict(id=f"{p['doc']}#{p['page']}", path=str(D / p["doc"]), doc=p["doc"], page=p["page"], kind=p["kind"], qids=p["qids"]) for p in m["pages"]]
    res = pickle.load(open(pathlib.Path(work) / f"{split}_all.pkl", "rb")); assert [r["id"] for r in res] == [u["id"] for u in units]
    X = np.array([r["feats"] for r in res]); S = np.array([[r["res"][p]["sec"] for p in R.PN] for r in res]); prof = np.array([r["prof_sec"] for r in res])
    L = np.array([[sum(P.local_hits(r["res"][p], [qa[i] for i in u["qids"]])) for p in R.PN] for r, u in zip(res, units)])
    return dict(units=units, qa=qa, res=res, X=X, S=S, prof=prof, L=L, G=L - L[:, [0]], nq=sum(len(u["qids"]) for u in units))


def paper_hits(split="test"): return pickle.load(open(PAPER / "hits" / f"{split}.pkl", "rb"))


def rf(): return pickle.load(open(PAPER / "routers.pkl", "rb"))["rf"]


def paper_plan(d, st, bf):
    """the paper's page-level plan: RF predictions, budget from the paper run's measured path totals"""
    ps = st["_meta"]["path_sec"]; Gp, Cp = rf().predict(d["X"]); return plan(Gp, Cp, bf * (ps[2] - ps[0])), Gp, Cp


def save(name, obj): json.dump(obj, open(OUT / f"{name}.json", "w"), indent=1, default=float); print(json.dumps(obj, indent=1, default=float)[:3000])


# ---------------------------------------------------------------- check
def step_check(work):
    d = load_split("test", work); st = paper_hits(); n = len(d["units"]); out = {}
    for name, lv in (("uniform_fast", [0] * n), ("uniform_heavy", [2] * n)):
        h, _ = M.hits_for(d, lv, 0.0, False); ref = st[(name, None)]["hits"]
        out[name] = dict(recall_new=np.mean(list(h.values())), recall_paper=np.mean(list(ref.values())), same_hits=int(sum(h[q] == ref[q] for q in h)), n=len(h))
    lv, _, _ = paper_plan(d, st, 0.3); h, _ = M.hits_for(d, lv, 0.0, True); ref = st[("page_rf", 0.3)]
    out["page_rf_0.3"] = dict(recall_new=np.mean(list(h.values())), recall_paper=np.mean(list(ref["hits"].values())), same_hits=int(sum(h[q] == ref["hits"][q] for q in h)),
                             mix_new=(np.bincount(lv, minlength=3) / n).tolist(), mix_paper=ref["mix"])
    out["path_sec_new"] = d["S"].sum(0).tolist(); out["path_sec_paper"] = st["_meta"]["path_sec"]
    save("check", out)


# ---------------------------------------------------------------- case study
def step_case(work):
    d = load_split("test", work); st = paper_hits(); lv, Gp, Cp = paper_plan(d, st, 0.3)
    by = collections.defaultdict(list)
    for i, u in enumerate(d["units"]):
        if u["doc"].endswith(".pdf"): by[u["doc"]].append(i)
    doc = max(by, key=lambda k: (len({d["units"][i]["kind"] for i in by[k]}), len(by[k]), k))   # most page types, then most pages
    fast, routed, heavy = st[("uniform_fast", None)]["hits"], st[("page_rf", 0.3)]["hits"], st[("uniform_heavy", None)]["hits"]
    pages = []
    for i in by[doc]:
        u = d["units"][i]; x = d["X"][i]
        pages.append(dict(page=u["page"] + 1, kind=u["kind"], words=int(x[F["n_words"]]), images=int(x[F["n_imgs"]]), num_line_frac=float(x[F["num_line_frac"]]),
                          img_area=float(x[F["img_area"]]), pred_gain_medium=float(Gp[i, 1]), pred_gain_heavy=float(Gp[i, 2]), pred_cost_medium_ms=1000 * float(Cp[i, 1]),
                          pred_cost_heavy_ms=1000 * float(Cp[i, 2]), true_gain_medium=int(d["G"][i, 1]), true_gain_heavy=int(d["G"][i, 2]),
                          sec_fast_ms=1000 * d["S"][i, 0], sec_medium_ms=1000 * d["S"][i, 1], sec_heavy_ms=1000 * d["S"][i, 2], path=R.PN[lv[i]],
                          n_q=len(u["qids"]), fast_found=int(sum(fast[q] for q in u["qids"])), routed_found=int(sum(routed[q] for q in u["qids"])),
                          heavy_found=int(sum(heavy[q] for q in u["qids"]))))
    tot = lambda k: sum(p[k] for p in pages)
    routed_ms = sum(p[f"sec_{p['path']}_ms"] for p in pages)
    out = dict(doc=doc, n_pages=len(pages), kinds=sorted({p["kind"] for p in pages}), pages=pages,
               totals=dict(n_q=tot("n_q"), fast_found=tot("fast_found"), routed_found=tot("routed_found"), heavy_found=tot("heavy_found"),
                           fast_ms=tot("sec_fast_ms"), routed_ms=routed_ms, heavy_ms=tot("sec_heavy_ms")),
               questions=[dict(page=d["units"][i]["page"] + 1, q=d["qa"][q]["q"], gold=d["qa"][q]["gold"], fast=fast[q], routed=routed[q]) for i in by[doc] for q in d["units"][i]["qids"]])
    save("case", out)
    # thumbnails for the figure
    D = pathlib.Path("data/test"); pdf = pymupdf.open(D / doc); fig = pathlib.Path("paper/acl/figures/case_pages"); fig.mkdir(parents=True, exist_ok=True)
    for k, pg in enumerate(pdf): pg.get_pixmap(dpi=60).save(fig / f"t{k + 1:02d}.png")


# ---------------------------------------------------------------- rule removal
def _heavy_scan_from_ocr(u, text):
    """heavy-path output of a scanned page given its OCR text (same steps as pipeline.extract, without re-running OCR)"""
    prefix = f"[{pathlib.Path(u['path']).name} p{u['page'] + 1}] "; chunks, tables = [], []
    rec = P.recover_tables(text)
    for t in rec: chunks += P.row_chunks(prefix, t["ctx"], t["header"], t["rows"]); tables.append(t)
    chunks += [prefix + c for c in P.chunk_text(text)]
    return dict(chunks=chunks, tables=tables), rec


def scan_table_items(work):
    items = []
    for split, f in (("cal", "cal_scan_table_only.pkl"), ("test", "test_all.pkl")):
        m = json.load(open(f"data/{split}/manifest.json")); qa = {q["id"]: q for q in m["qa"]}
        units = {f"{p['doc']}#{p['page']}": dict(path=f"data/{split}/{p['doc']}", page=p["page"], kind=p["kind"], qids=p["qids"], split=split) for p in m["pages"]}
        for r in pickle.load(open(pathlib.Path(work) / f, "rb")):
            u = units[r["id"]]
            if u["kind"] == "scan_table": items.append((u, [qa[i] for i in u["qids"]], r["ocr"]))
    return items


def step_rules(work):
    items = scan_table_items(work); out = {}
    for clean in (True, False):
        hits = nq = rec_ok = 0; sql = 0
        for u, qs, ocr in items:
            res, rec = _heavy_scan_from_ocr(u, ocr[(6, clean)]); h = P.local_hits(res, qs); hits += sum(h); nq += len(qs); rec_ok += bool(rec)
            st = P.SqlStore(res["tables"]) if res["tables"] else None; sql += sum(int(st is not None and st.lookup(q["q"]) == q["gold"]) for q in qs)
        out["rules_removed" if clean else "rules_kept"] = dict(evidence=hits / nq, table_recovered=rec_ok / len(items), sql_answers=sql / nq, n_pages=len(items), n_q=nq)
    save("rules", out)


# ---------------------------------------------------------------- error analysis (heavy path, scanned tables)
def _norm(s): return re.sub(r"[^a-z0-9.]", "", s.lower())


def step_errors(work):
    items = scan_table_items(work); cats = collections.Counter(); ex = collections.defaultdict(list); n = 0
    for u, qs, ocr in items:
        text = ocr[(6, True)]; res, rec = _heavy_scan_from_ocr(u, text); h = P.local_hits(res, qs)
        for q, ok in zip(qs, h):
            n += 1
            if ok: cats["found"] += 1; continue
            ent, col, val = q["keys"]
            if not rec: c = "no_table_recovered"; detail = ""
            else:
                t = rec[0]; row = next((r for r in t["rows"] if _norm(r[0]) == _norm(ent)), None)
                hdr = [_norm(x) for x in t["header"]]
                if row is None:
                    # the row may exist with a misread entity name: look for the gold value anywhere in the rows
                    near = next((r for r in t["rows"] if val in r[1:]), None)
                    c = "entity_misread" if near is not None else "row_lost"; detail = f"{ent} -> {near[0]}" if near else ent
                elif _norm(col) not in hdr: c = "header_misread"; detail = f"{col} -> {' '.join(t['header'])}"
                else:
                    j = hdr.index(_norm(col)); got = row[j] if j < len(row) else ""
                    c = "value_misread" if got != val else "other"; detail = f"{val} -> {got}"
            cats[c] += 1
            if len(ex[c]) < 6: ex[c].append(dict(doc=u["path"], page=u["page"] + 1, q=q["q"], gold=q["gold"], detail=detail))
    save("errors", dict(n_q=n, categories=dict(cats), examples=ex))


# ---------------------------------------------------------------- cell text: rebuilt vs native
def pdf_tables_native(pg, words):
    try: tabs = pg.find_tables().tables
    except Exception: return []
    out = []
    for tb in tabs:
        rows = [[(c or "").replace("\n", " ").strip() for c in r] for r in tb.extract()]
        if len(rows) >= 3 and len(rows[0]) >= 2 and not any(P.NUM.match(h) for h in rows[0][1:]):
            out.append((pymupdf.Rect(tb.bbox), rows[0], [r for r in rows[1:] if len(r) == len(rows[0]) and r[0]]))
    return out


def step_cells(work):
    orig = P.pdf_tables; out = {}; examples = []
    for variant, fn in (("rebuilt", orig), ("native", pdf_tables_native)):
        P.pdf_tables = fn; hits = nq = 0; split_dec = 0
        for split in ("cal", "test"):
            m = json.load(open(f"data/{split}/manifest.json")); qa = {q["id"]: q for q in m["qa"]}
            for p in m["pages"]:
                if p["kind"] not in ("table", "mixed"): continue
                u = dict(path=f"data/{split}/{p['doc']}", page=p["page"]); qs = [qa[i] for i in p["qids"] if qa[i]["qtype"] == "table"]
                if not qs: continue
                r = P.extract(u, "medium"); h = P.local_hits(r, qs); hits += sum(h); nq += len(qs)
                if variant == "native" and len(examples) < 3:
                    pg = P._doc(u["path"])[u["page"]]; tb = pg.find_tables().tables
                    if tb:
                        for row in tb[0].extract()[1:4]:
                            if any(c and "\n" in c for c in row): examples.append(dict(doc=u["path"], page=p["page"] + 1, row=row)); break
        out[variant] = dict(evidence_table_questions=hits / nq, n_q=nq)
    P.pdf_tables = orig; out["examples_native_multiline_cells"] = examples; save("cells", out)


# ---------------------------------------------------------------- rows per chunk
def step_chunks(work):
    d = load_split("test", work); st = paper_hits(); n = len(d["units"]); lv30, _, _ = paper_plan(d, st, 0.3)
    cached = {r["id"]: r["ocr"] for r in d["res"]}; orig_ocr, orig_rc = P.ocr, P.row_chunks; cur = {}
    P.ocr = lambda pg, psm, clean: cached[cur["id"]][(psm, clean)]
    qk = {q["id"]: q["qtype"] for q in d["qa"].values()}; out = {}
    try:
        for per in (1, 4, 8, 16):
            P.row_chunks = lambda prefix, ctx, header, rows, per=per: orig_rc(prefix, ctx, header, rows, per)
            heavy = []
            for u, r in zip(d["units"], d["res"]):
                cur["id"] = u["id"]; heavy.append(P.extract(u, "heavy"))
            res2 = [dict(r, res=dict(r["res"], heavy=hv)) for r, hv in zip(d["res"], heavy)]; d2 = dict(d, res=res2)
            row_len = [len(c.split()) for hv in heavy for c in hv["chunks"] if "=" in c and " || " in c or ("=" in c and ";" in c)]
            txt_len = [len(c.split()) for hv in heavy for c in hv["chunks"] if "=" not in c]
            row = dict(mean_words_table_chunk=float(np.mean(row_len)), mean_words_text_chunk=float(np.mean(txt_len)), n_chunks=sum(len(hv["chunks"]) for hv in heavy))
            for name, lv in (("heavy_everywhere", [2] * n), ("routed_30", lv30)):
                h, _ = M.hits_for(d2, lv, 0.0, False)
                row[name] = dict(all=np.mean(list(h.values())), **{t: np.mean([v for q, v in h.items() if qk[q] == t]) for t in ("fact", "table", "chart")})
            out[f"rows_per_chunk_{per}"] = row; print(per, row, flush=True)
        h, _ = M.hits_for(d, [0] * n, 0.0, False)
        out["fast_everywhere"] = dict(all=np.mean(list(h.values())), **{t: np.mean([v for q, v in h.items() if qk[q] == t]) for t in ("fact", "table", "chart")})
    finally:
        P.ocr, P.row_chunks = orig_ocr, orig_rc
    save("chunks", out)


# ---------------------------------------------------------------- planner noise floor
def step_floor(work):
    d = load_split("test", work); st = paper_hits(); ps = st["_meta"]["path_sec"]; Gp, Cp = rf().predict(d["X"]); out = {}
    for bf in (0.15, 0.3, 0.7):
        B = bf * (ps[2] - ps[0])
        for mg in (0.0, 0.1):
            lv = plan(Gp, Cp, B, min_gain=mg); h, sec = M.hits_for(d, lv, 0.0, True)
            wasted = int(sum(1 for i, l in enumerate(lv) if l > 0 and d["G"][i, l] <= 0))
            out[f"beta_{bf}_floor_{mg}"] = dict(recall=np.mean(list(h.values())), sec=sec, upgraded=int(sum(l > 0 for l in lv)), upgraded_without_gain=wasted)
            print(bf, mg, out[f"beta_{bf}_floor_{mg}"], flush=True)
    save("floor", out)


if __name__ == "__main__":
    t0 = time.time(); globals()[f"step_{sys.argv[1]}"](sys.argv[2]); print("done", round(time.time() - t0), "s")
