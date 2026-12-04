import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import numpy as np, pymupdf, pytest
import pipeline as P
from router import plan
import rag_ingest as CLI


def test_chunk_text_covers_all_words_with_overlap():
    words = [f"w{i}" for i in range(500)]; ch = P.chunk_text(" ".join(words), n=100, ov=20)
    assert all(len(c.split()) <= 100 for c in ch)
    assert set(" ".join(ch).split()) == set(words)
    assert set(ch[0].split()[-20:]) == set(ch[1].split()[:20])


@pytest.mark.parametrize("seed", range(5))
def test_plan_respects_budget_and_is_monotone(seed):
    rng = np.random.default_rng(seed); n = 60
    C = np.sort(rng.uniform(0.001, 2, (n, 3)), axis=1); C[:, 0] = 0.001
    G = np.sort(rng.uniform(0, 3, (n, 3)), axis=1); G[:, 0] = 0
    prev = -1
    for B in (0, 1, 5, 20, 1e9):
        lv = plan(G, C, B); spent = sum(C[i, l] - C[i, 0] for i, l in enumerate(lv)); gain = sum(G[i, l] for i, l in enumerate(lv))
        assert set(lv) <= {0, 1, 2} and spent <= B + 1e-9 and gain >= prev - 1e-9; prev = gain
    assert plan(G, C, 0) == [0] * n


def test_plan_never_upgrades_zero_gain_pages():
    G = np.zeros((10, 3)); C = np.tile([0.001, 0.2, 1.0], (10, 1)); assert plan(G, C, 1e9) == [0] * 10


def test_evidence_matching_respects_number_boundaries():
    q = dict(keys=["Mikuseabad", "Revenue", "4842.2"])
    assert P.ev("Entity=Mikuseabad; Revenue=4842.2", q)
    assert not P.ev("Entity=Mikuseabad; Revenue=14842.2", q)
    assert not P.ev("Entity=Mikuseabad; Revenue=4842.25", q)
    assert not P.ev("Entity=Mikuseabadx; Revenue=4842.2", q)


def test_sql_store_point_lookup_and_code_disambiguation():
    t = [dict(ctx="Table T1: stats", header=["Entity", "Rev"], rows=[["Alpha", "1.5"], ["Beta", "2.5"]]),
         dict(ctx="Table T2: stats", header=["Entity", "Rev"], rows=[["Alpha", "9.9"]])]
    st = P.SqlStore(t)
    assert st.lookup("In Table T1, what is the Rev of Alpha?") == "1.5"
    assert st.lookup("In Table T2, what is the Rev of Alpha?") == "9.9"
    assert st.lookup("what is the Rev of Alpha?") is None          # ambiguous across tables -> refuse to guess


def test_recover_tables_from_ocr_text():
    ocr = "Table T9 title\nEntity Revenue Cost Output\n| Kalapura 11.0 3.0 100.0\nKalapurb 48.3 4.7 109.9\nKalapurc 85.6 6.4 119.8\n"
    t = P.recover_tables(ocr)
    assert t and t[0]["header"] == ["Entity", "Revenue", "Cost", "Output"] and len(t[0]["rows"]) == 3 and t[0]["rows"][0][0] == "Kalapura"


def test_index_graph_prunes_hubs_and_ranks_rare_entity():
    chunks = [f"The Board reviewed Project Alpha-{i} in 2020 with Zorbix{i}." for i in range(40)] + ["Mikuseabad recorded Revenue 42.0 under Project Gamma-1."]
    idx = P.Index(chunks, [], dense=False)
    assert "board" not in idx.vocab and "mikuseabad" in idx.vocab               # hub pruned, rare kept
    assert idx.search("What is the Revenue of Mikuseabad?", 1)[0].startswith("Mikuseabad")


def _text_pdf(path, text):
    d = pymupdf.open(); p = d.new_page(); assert p.insert_textbox(pymupdf.Rect(72, 72, 520, 700), text, fontsize=11) > 0; d.save(path)


def _scan_pdf(path, text, fontsize=12):
    d = pymupdf.open(); p = d.new_page(); p.insert_text((72, 100), text, fontsize=fontsize); pix = p.get_pixmap(dpi=150)
    out = pymupdf.open(); q = out.new_page(); q.insert_image(q.rect, stream=pix.tobytes("png")); out.save(path)


def test_profiler_distinguishes_text_and_scan(tmp_path):
    _text_pdf(tmp_path / "t.pdf", " ".join(["alpha"] * 40)); _scan_pdf(tmp_path / "s.pdf", "Scanned page of Zorbix report")
    F = {k: i for i, k in enumerate(P.FEATS)}
    ft, _ = P.profile(dict(path=str(tmp_path / "t.pdf"), page=0)); fs, _ = P.profile(dict(path=str(tmp_path / "s.pdf"), page=0))
    assert ft[F["has_text"]] == 1 and ft[F["n_imgs"]] == 0 and fs[F["has_text"]] == 0 and fs[F["n_imgs"]] == 1


class StubRouter:
    """heavy only pays off on pages without a text layer"""
    def predict(self, X):
        X = np.asarray(X); n = len(X); G = np.zeros((n, 3)); C = np.tile([0.001, 0.05, 1.0], (n, 1)); G[:, 2] = (X[:, P.FEATS.index("has_text")] == 0) * 3.0; G[:, 1] = 0
        return G, C


def test_cli_budget_zero_keeps_everything_fast_and_big_budget_ocrs_the_scan(tmp_path):
    docs = tmp_path / "docs"; docs.mkdir(); _text_pdf(docs / "t.pdf", " ".join(["alpha"] * 40)); _scan_pdf(docs / "s.pdf", "Scanned page of Zorbix report")
    lo = CLI.ingest(docs, 0.0, tmp_path / "lo", StubRouter()); hi = CLI.ingest(docs, 1.0, tmp_path / "hi", StubRouter())
    assert {x["path"] for x in lo} == {"fast"}
    assert {x["page"]: x["path"] for x in hi} == {"t.pdf#0": "fast", "s.pdf#0": "heavy"}
    assert any("zorbix" in c.lower() for c in __import__("json").load(open(tmp_path / "hi" / "chunks.json")))
    assert not any("zorbix" in c.lower() for c in __import__("json").load(open(tmp_path / "lo" / "chunks.json")))


@pytest.mark.xfail(strict=True, reason="known limitation: grid-rule removal (LINE_PX=40 px at 200 dpi) erases strokes of fonts > ~18 pt; LINE_PX=100 fixes it but lowers scanned-table recall 0.643 -> 0.571 (linepx_check.py)")
def test_known_limitation_large_font_headings_are_damaged_by_rule_removal(tmp_path):
    _scan_pdf(tmp_path / "big.pdf", "Scanned page of Zorbix report", fontsize=28)
    r = P.extract(dict(path=str(tmp_path / "big.pdf"), page=0, id="x"), "heavy"); assert any("zorbix" in c.lower() for c in r["chunks"])


# ---- "guard" switch: a rebuilt table that lost words stays plain text --------------------------------------------------
def _guard_pdf(tmp_path):
    import pymupdf
    p = tmp_path / "g.pdf"; d = pymupdf.open(); pg = d.new_page()
    for i, w in enumerate(["Quartzite", "Zephyrine", "Morwenna", "Oblivion"]): pg.insert_text((72 + 90 * i, 100), w, fontsize=11)
    d.save(str(p)); return str(p)


def test_table_retention_counts_lost_words():
    import pymupdf
    import pipeline as P
    bb = pymupdf.Rect(0, 0, 100, 100); words = [(10, 10, 20, 20, "alpha"), (30, 10, 40, 20, "beta"), (50, 10, 60, 20, "gamma"), (200, 10, 210, 20, "outside")]
    assert P.table_retention(words, bb, ["alpha", "beta"], [["gamma", "x"]]) == 1.0
    assert P.table_retention(words, bb, ["alpha"], [["x"]]) == pytest.approx(1 / 3)


def test_guard_keeps_plain_text_when_table_loses_words(tmp_path, monkeypatch):
    import pymupdf
    import pipeline as P
    path = _guard_pdf(tmp_path); u = dict(path=path, page=0)
    lossy = lambda pg, words: [(pymupdf.Rect(0, 0, 600, 200), ["Quartzite", "Zephyrine"], [["1", "2"], ["3", "4"]])]   # drops Morwenna, Oblivion
    monkeypatch.setattr(P, "pdf_tables", lossy)
    monkeypatch.setattr(P, "OPTS", set())
    off = " ".join(P.extract(u, "medium")["chunks"])
    assert "Morwenna" not in off                       # default: the words inside the box are replaced by the lossy table
    monkeypatch.setattr(P, "OPTS", {"guard"})
    on = " ".join(P.extract(u, "medium")["chunks"])
    assert "Morwenna" in on and "Oblivion" in on       # guard: table rejected, words stay as text
    assert P.extract(u, "heavy")["tables"] == []


# ---- "textlabels": router gain labelled by overlap with the true page text, not by question hits ------------------------
def test_text_gain_labels_pages_without_questions():
    import real_eval as RE
    mk = lambda ch: {"chunks": ch, "tables": [], "sec": 0.0}
    res = [dict(res={"fast": mk([]), "medium": mk([]), "heavy": mk(["alpha beta gamma delta"])}),   # scan: fast reads nothing, heavy reads everything
           dict(res={p: mk(["alpha beta gamma delta"]) for p in ("fast", "medium", "heavy")})]      # digital: no path gains
    d = dict(units=[dict(doc="a.pdf", page=0), dict(doc="a.pdf", page=1)], res=res, nq=0)            # no question on either page
    G, F = RE.text_gain(d, {("a.pdf", 0): "alpha beta gamma delta", ("a.pdf", 1): "alpha beta gamma delta"})
    assert F[0, 2] == 1.0 and F[0, 0] == 0.0 and (G[1] == 0).all()
    d["nq"] = 2; G, _ = RE.text_gain(d, {("a.pdf", 0): "alpha beta gamma delta", ("a.pdf", 1): "alpha beta gamma delta"})
    assert G[0, 2] == pytest.approx(1.0)       # F1 gain 1.0 x (2 questions / 2 pages)
