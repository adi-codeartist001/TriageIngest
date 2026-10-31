"""Aggregate-query workload (sum / argmax / count-above) over 40 digital-table PDF pages + 20 CSVs, all in ONE index.
A) RAG-only upper bound: top-5 chunks -> a PERFECT reader that aggregates every row it was shown (an LLM can do no better than this).
B) SQL store: templated intent parser -> SQL over the tables recovered at ingestion. (Templated parsing is the offline stand-in for LLM text-to-SQL.)
Gold is computed from the generating data. Run: python agg_eval.py"""
import io, re, json, pathlib, shutil, random
import numpy as np, pymupdf
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
import gen_corpus as G, pipeline as P

OUT = pathlib.Path("data/agg"); N_PDF, N_CSV = 40, 20


def make():
    shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True); g = G.Gen(77); items = []; qa = []
    for k in range(N_PDF + N_CSV):
        is_csv = k >= N_PDF; code = g.code("T"); ncols = g.r.randint(3, 5); nrows = g.r.randint(40, 200) if is_csv else g.r.randint(12, 40)
        cols, rows = G.make_table_data(g, nrows, ncols); name = f"{code}.csv" if is_csv else f"agg_{code}.pdf"
        if is_csv: (OUT / name).write_text(",".join(["Entity"] + cols) + "\n" + "\n".join(",".join(r) for r in rows) + "\n")
        else:
            t = Table([["Entity"] + cols] + rows, rowHeights=15, colWidths=[110] + [95] * ncols)
            t.setStyle(TableStyle([("FONTSIZE", (0, 0), (-1, -1), 9), ("ALIGN", (1, 0), (-1, -1), "RIGHT"), ("GRID", (0, 0), (-1, -1), .5, colors.black)]))
            buf = io.BytesIO(); SimpleDocTemplate(buf, pagesize=A4, topMargin=36, bottomMargin=36).build([Paragraph(f"Table {code}: Consolidated sectoral statistics, Zone {g.r.randint(1, 40)}", G.SS["Heading3"]), Spacer(1, 4), t])
            assert len(pymupdf.open("pdf", buf.getvalue())) == 1; (OUT / name).write_bytes(buf.getvalue())
        items.append(dict(path=str(OUT / name), page=0, id=name, code=code))
        for ci in g.r.sample(range(ncols), 2):
            v = [float(r[ci + 1]) for r in rows]; thr = round(float(np.median(v)), 1); c = cols[ci]; ref = f"dataset {code}" if is_csv else f"Table {code}"
            qa.append(dict(kind="sum", q=f"What is the total {c} across all entities in {ref}?", code=code, col=c, gold=round(sum(v), 1)))
            qa.append(dict(kind="argmax", q=f"Which entity has the highest {c} in {ref}?", code=code, col=c, gold=rows[int(np.argmax(v))][0]))
            qa.append(dict(kind="count", q=f"How many entities in {ref} have {c} above {thr}?", code=code, col=c, thr=thr, gold=sum(x > thr for x in v)))
    return items, qa


def reader_from_chunks(top, code, col, kind, thr):
    """perfect aggregating reader limited to what retrieval returned"""
    vals = {}
    for ch in top:
        if code.lower() not in ch.lower(): continue
        for seg in ch.split(" || ")[0:]:
            m = dict(re.findall(r"(\w+)=([^;|]+)", seg))
            if "Entity" in m and col in m: vals[m["Entity"].strip()] = float(m[col])
    if not vals: return None
    if kind == "sum": return round(sum(vals.values()), 1)
    if kind == "argmax": return max(vals, key=vals.get)
    return sum(v > thr for v in vals.values())


def sql_answer(idx, q):
    st = idx.sql; code = q["code"].lower(); m = next((m for m in st.meta if code in m["ctx"]), None)
    if m is None or q["col"].lower() not in m["cols"]: return None
    j = m["cols"].index(q["col"].lower()); t = f"t{m['i']}"
    if q["kind"] == "sum": return round(st.con.execute(f"SELECT SUM(CAST(c{j} AS REAL)) FROM {t}").fetchone()[0], 1)
    if q["kind"] == "argmax": return st.con.execute(f"SELECT c0 FROM {t} ORDER BY CAST(c{j} AS REAL) DESC LIMIT 1").fetchone()[0]
    return st.con.execute(f"SELECT COUNT(*) FROM {t} WHERE CAST(c{j} AS REAL) > ?", (q["thr"],)).fetchone()[0]


def ok(pred, gold): return pred is not None and (abs(pred - gold) < 0.06 if isinstance(gold, float) else pred == gold)


def main():
    items, qa = make(); chunks, tables = [], []
    for u in items: r = P.extract(u, "heavy"); chunks += r["chunks"]; tables += r["tables"]
    idx = P.Index(chunks, tables, dense=False); res = {k: [0, 0, 0] for k in ("sum", "argmax", "count")}
    for q in qa:
        top = idx.search(q["q"], 5); a = reader_from_chunks(top, q["code"], q["col"], q["kind"], q.get("thr")); b = sql_answer(idx, q)
        r = res[q["kind"]]; r[0] += ok(a, q["gold"]); r[1] += ok(b, q["gold"]); r[2] += 1
    print(f"{len(items)} tables, {len(qa)} aggregate questions, {len(chunks)} chunks")
    print(f"{'type':8s} {'RAG top-5 + perfect reader':>27s} {'SQL store':>10s}")
    for k, (a, b, n) in res.items(): print(f"{k:8s} {a / n:27.3f} {b / n:10.3f}   (n={n})")
    tot = [sum(v[i] for v in res.values()) for i in range(3)]; print(f"{'all':8s} {tot[0] / tot[2]:27.3f} {tot[1] / tot[2]:10.3f}")
    json.dump({k: dict(rag=v[0] / v[2], sql=v[1] / v[2], n=v[2]) for k, v in res.items()}, open("agg_results.json", "w"), indent=1)


if __name__ == "__main__": main()
