"""Live demo: route ONE mixed document page-by-page, then ask questions fast-only vs routed.
usage: python demo.py [--doc doc2_010.pdf] [--budget 0.25]      (uses cached extraction: no OCR wait on stage)"""
import json, pickle, pathlib, argparse, collections
import numpy as np
from rich import box
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
import pipeline as P
from router import LearnedRouter, plan

con = Console()


def get_router():
    f = pathlib.Path("router.pkl")
    if f.exists(): return pickle.load(open(f, "rb"))
    import run_bench as R
    cal = R.load("cal"); rt = LearnedRouter().fit(cal["X"], cal["G"], cal["S"]); pickle.dump(rt, open(f, "wb")); return rt


def snippet(chunk, q, w=170):
    c = " ".join(chunk.split()); ent = q["keys"][0]; i = c.lower().find(ent.lower()); i = max(i - 40, 0) if i >= 0 else 0
    return ("…" if i else "") + c[i:i + w] + "…"


def answer(units_idx, res, levels, q):
    chunks, tables = [], []
    for i, l in zip(units_idx, levels): r = res[i]["res"][P.PATHS[l]]; chunks += r["chunks"]; tables += r["tables"]
    idx = P.Index(chunks, tables); top = idx.search(q["q"]); hit = [c for c in top if P.ev(c, q)]; sql = idx.sql.lookup(q["q"])
    return (hit[0] if hit else top[0]), bool(hit), sql


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--doc"); ap.add_argument("--budget", type=float, default=0.6); a = ap.parse_args()
    D = pathlib.Path("data/test"); m = json.load(open(D / "manifest.json")); qa = {q["id"]: q for q in m["qa"]}; res = pickle.load(open(D / "cache.pkl", "rb"))
    units = [dict(id=f"{p['doc']}#{p['page']}", doc=p["doc"], page=p["page"], kind=p["kind"], qids=p["qids"]) for p in m["pages"]]
    by = collections.defaultdict(list)
    for i, u in enumerate(units): by[u["doc"]].append(i)
    doc = a.doc or max((d for d in by if d.endswith(".pdf")), key=lambda d: (len({units[i]["kind"] for i in by[d]}), len(by[d])))
    ix = by[doc]; rt = get_router()
    X = np.array([res[i]["feats"] for i in ix]); S = np.array([[res[i]["res"][p]["sec"] for p in P.PATHS] for i in ix]); prof = np.array([res[i]["prof_sec"] for i in ix])
    G, C = rt.predict(X); B = a.budget * (S[:, 2].sum() - S[:, 0].sum()); lv = plan(G, C, B)
    con.rule(f"[bold]Cost-aware ingestion demo[/]  |  {doc}  |  {len(ix)} pages  |  budget = {a.budget:.0%} of full-heavy extra cost")
    t = Table(box=box.SIMPLE_HEAVY, header_style="bold")
    for h, right in (("page", 0), ("words", 1), ("num-lines", 1), ("images", 1), ("router decision", 0), ("gain if HEAVY", 1), ("cost if HEAVY", 1), ("actual cost", 1)): t.add_column(h, justify="right" if right else "left")
    F = {k: j for j, k in enumerate(P.FEATS)}; colour = ["green", "yellow", "red"]
    for r, i in enumerate(ix):
        x = X[r]
        t.add_row(str(units[i]["page"] + 1), str(int(x[F["n_words"]])), f"{x[F['num_line_frac']]:.0%}", str(int(x[F["n_imgs"]])), f"[{colour[lv[r]]}]{P.PATHS[lv[r]].upper()}[/]",
                  f"+{G[r, 2]:.1f} q", f"{C[r, 2] * 1000:.0f} ms", f"{S[r, lv[r]] * 1000:.0f} ms")
    con.print(t)
    routed = S[np.arange(len(ix)), lv].sum() + prof.sum()
    con.print(f"ingestion time  fast-only [green]{S[:, 0].sum():.2f}s[/]   [bold]routed[/] [yellow]{routed:.2f}s[/] (incl. profiling {prof.sum() * 1000:.0f} ms)   heavy-everywhere [red]{S[:, 2].sum():.2f}s[/]\n")
    shown = set()
    for r, i in enumerate(ix):
        k = units[i]["kind"]
        if k in shown or not units[i]["qids"]: continue
        shown.add(k); q = qa[units[i]["qids"][0]]
        cf, hf, sf = answer(ix, res, [0] * len(ix), q); cr, hr, sr = answer(ix, res, lv, q)
        fmt = lambda c, h, s: ("[green]✔ evidence retrieved[/]" if h else "[red]✘ evidence missing[/]") + (f"   SQL → [cyan]{s}[/]" if s else "") + "\n[dim]" + snippet(c, q) + "[/]"
        con.print(Panel(f"[bold]Q ({k}, page {units[i]['page'] + 1}):[/] {q['q']}   [dim]gold = {q['gold']}[/]\n\n[bold]FAST-ONLY[/]  {fmt(cf, hf, sf)}\n\n[bold]ROUTED[/] ({P.PATHS[lv[r]]})  {fmt(cr, hr, sr)}", box=box.ROUNDED))


if __name__ == "__main__": main()
