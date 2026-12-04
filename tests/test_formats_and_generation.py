"""Tests for the format-detection layer (TXT / MD / TSV / XLSX / DOCX / images) and the answer-generation metrics."""
import json
import numpy as np, pymupdf, pytest
import pipeline as P
import rag_ingest as CLI
import generate as GEN


class AllHeavy:
    """stub router: every unit gains from heavy, so a big budget routes everything heavy"""
    def predict(self, X):
        n = len(X); G = np.tile([0.0, 1.0, 2.0], (n, 1)); C = np.tile([0.001, 0.01, 0.1], (n, 1)); return G, C


def _mixed_folder(tmp_path):
    import openpyxl, docx
    d = tmp_path / "docs"; d.mkdir()
    (d / "notes.txt").write_text("The Zorbix Council approved Rs 512.4 crore for Project Kavach-7 in 2024.")
    (d / "readme.md").write_text("# Notes\nThe Quillon Board recorded 88.1 thousand beneficiaries.")
    (d / "stats.tsv").write_text("Entity\tRevenue\tCost\nAlphapur\t10.5\t3.2\nBetanagar\t20.25\t4.4\n")
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Zone1"; ws.append(["Entity", "Yield", "Exports"]); ws.append(["Gammaganj", 41.5, 7.25]); ws.append(["Deltawal", 12.0, 9.75])
    ws2 = wb.create_sheet("Zone2"); ws2.append(["Entity", "Output"]); ws2.append(["Epsilonabad", 3.5]); ws2.append(["Zetapur", 4.5]); wb.save(d / "book.xlsx")
    doc = docx.Document(); doc.add_paragraph("Annual report of the Mehra Trust."); doc.add_paragraph("Table T77: district outputs")
    t = doc.add_table(rows=3, cols=2); [setattr(t.cell(i, j), "text", v) for i, row in enumerate([["Entity", "Output"], ["Kalapur", "301.5"], ["Ranagar", "77.0"]]) for j, v in enumerate(row)]
    doc.save(d / "report.docx")
    p = pymupdf.open(); pg = p.new_page(); pg.insert_text((72, 100), "Scanned memo Zorbix 4242.5", fontsize=14)
    pg.get_pixmap(dpi=200).save(str(d / "memo.png"))
    return d


def test_format_detection_finds_every_unit(tmp_path):
    d = _mixed_folder(tmp_path); ids = [u["id"] for u in CLI.build_units(d)]
    assert ids == ["book.xlsx#0", "book.xlsx#1", "memo.png#0", "notes.txt#0", "readme.md#0", "report.docx#0", "stats.tsv#0"]


def test_native_tables_are_structured_and_queryable(tmp_path):
    d = _mixed_folder(tmp_path)
    text, tabs = P.read_struct(str(d / "report.docx")); assert "Mehra Trust" in text and tabs[0]["ctx"] == "Table T77: district outputs"
    assert tabs[0]["header"] == ["Entity", "Output"] and tabs[0]["rows"] == [["Kalapur", "301.5"], ["Ranagar", "77"]] or tabs[0]["rows"][0] == ["Kalapur", "301.5"]
    _, xt = P.read_struct(str(d / "book.xlsx"), 1); assert xt[0]["header"] == ["Entity", "Output"] and xt[0]["rows"][0] == ["Epsilonabad", "3.5"]
    h = P.extract(dict(path=str(d / "book.xlsx"), page=0, id="x"), "heavy"); st = P.SqlStore(h["tables"])
    assert st.lookup("what is the Exports of Gammaganj?") == "7.25"
    f = P.extract(dict(path=str(d / "book.xlsx"), page=0, id="x"), "fast"); assert f["tables"] == [] and any("Gammaganj" in c for c in f["chunks"])


def test_image_file_is_routed_like_a_scan_and_ocred(tmp_path):
    d = _mixed_folder(tmp_path); u = dict(path=str(d / "memo.png"), page=0, id="memo.png#0"); F = {k: i for i, k in enumerate(P.FEATS)}
    feats, _ = P.profile(u); assert feats[F["has_text"]] == 0 and feats[F["n_imgs"]] == 1
    assert P.extract(u, "fast")["chunks"] == []
    assert any("zorbix" in c.lower() for c in P.extract(u, "heavy")["chunks"])


def test_cli_ingests_a_mixed_folder_end_to_end(tmp_path):
    d = _mixed_folder(tmp_path); log = CLI.ingest(d, 2.0, tmp_path / "st", AllHeavy())
    assert len(log) == 7 and {x["path"] for x in log} == {"heavy"}
    chunks = " ".join(json.load(open(tmp_path / "st" / "chunks.json"))).lower()
    for needle in ("zorbix council", "quillon", "alphapur", "gammaganj", "epsilonabad", "kalapur", "4242"): assert needle in chunks


def test_answer_metrics():
    assert GEN.exact_match("412.7", "412.7") == 1 and GEN.exact_match("Rs 412.7 crore", "412.7") == 1
    assert GEN.score("The value is 412.70", "412.7", ["x"], None)["correct"] == 1
    assert GEN.token_f1("412.7", "412.8") == 0 and GEN.numeric_match("1,234.5", "1234.5") == 1
    s = GEN.score("NOT FOUND", "412.7", ["nothing here"], None); assert s["abstain"] == 1 and s["faithful"] == 1 and s["correct"] == 0
    s = GEN.score("999.9", "412.7", ["Revenue=412.7"], None); assert s["hallucinated"] == 1 and s["grounded"] == 0
    s = GEN.score("412.7", "412.7", ["Revenue=1412.7"], None); assert s["grounded"] == 0          # digit boundary: 412.7 is not in 1412.7
    s = GEN.score("412.7", "412.7", ["no"], "412.7"); assert s["grounded"] == 1                    # grounded via the SQL lookup


def test_prompt_contains_context_and_sql():
    m = GEN.build_messages("What is X?", ["chunk one", "chunk two"], "5.5")
    assert m[0]["role"] == "system" and "[1] chunk one" in m[1]["content"] and "[table lookup] 5.5" in m[1]["content"]
    assert "[table lookup] no match" in GEN.build_messages("q", [], None)[1]["content"]


def test_llm_client_caches_and_falls_back_to_next_key(tmp_path):
    class Fake(GEN.GroqLLM):
        def _call(self, body, i, est):
            self.seen.append(i)
            if i == 0: raise GEN.QuotaExhausted("tokens per day")
            return "42"
    llm = Fake(key="k1", cache_path=tmp_path / "c.jsonl"); llm.keys = ["k1", "k2"]; llm.seen = []
    msgs = [dict(role="user", content="q")]
    assert llm.chat(msgs) == "42" and llm.seen == [0, 1]
    assert llm.chat(msgs) == "42" and llm.seen == [0, 1] and llm.hits == 1                     # second call served from cache
    again = Fake(key="k1", cache_path=tmp_path / "c.jsonl"); again.seen = []; assert again.chat(msgs) == "42" and again.seen == []   # cache persists on disk
    dead = Fake(key="k1", cache_path=tmp_path / "d.jsonl"); dead.keys = ["k1"]; dead.seen = []
    with pytest.raises(GEN.QuotaExhausted): dead.chat(msgs)


def test_secs_parser():
    assert GEN._secs("2.5s") == 2.5 and GEN._secs("1m26.4s") == pytest.approx(86.4) and GEN._secs("310ms") == pytest.approx(0.31)


def test_real_data_evidence_rule_needs_right_page_and_clean_match():
    import real_data as RD
    q = dict(doc="law_x.pdf", page=2, keys=[RD.norm("$1,234.5")])
    assert RD.ev_real("[law_x.pdf p3] total was $1,234.5 million", q)                    # right page, $ and commas ignored
    assert not RD.ev_real("[law_x.pdf p4] total was $1,234.5 million", q)                # same text on the wrong page does not count
    assert not RD.ev_real("[other.pdf p3] total was 1234.5", q)                           # wrong file
    assert not RD.ev_real("[law_x.pdf p3] total was 11234.5 and 1234.55", q)              # digit boundaries
    assert not RD.ev_real("[law_1234.5.pdf p3] nothing here", q)                          # the answer inside the file name is not evidence
    assert RD.norm("22 \\%") == "22%" and RD.contains("net 57% rise", "57%")


def test_real_data_selection_keeps_only_string_matchable_questions():
    import real_data as RD
    gt = {("law/a", 3): "The fee is $ 842 and the agent is Acme Corp."}
    mk = lambda **k: dict(doc_name="law/a", evidence_page_no=3, answer_form="Numeric", evidence_source="table", answers="842", **k)
    ok = mk(questions="q")
    assert RD.select_qas([ok], gt, {"table"}) == [ok]
    assert not RD.select_qas([dict(mk(questions="q"), answers="999")], gt, {"table"})           # answer not in the page text
    assert not RD.select_qas([dict(mk(questions="q"), answer_form="Yes/No")], gt, {"table"})
    assert not RD.select_qas([dict(mk(questions="q"), evidence_page_no=[3, 4])], gt, {"table"})   # multi-page evidence dropped


def test_real_data_matcher_handles_formatting_but_stays_strict_for_numbers():
    import real_data as RD
    mk = lambda gold: dict(doc="d.pdf", page=0, gold=gold, keys=[RD.norm(gold)])
    ev = lambda text, gold: RD.ev_real(f"[d.pdf p1] {text}", mk(gold))
    assert ev("best model E5mistral-7b here", "E 5 mistral-7b")                    # spaces inside a multi-word answer
    assert ev("signed by Shri D.G. Shah, Director", "Shri D. G. Shah")             # punctuation spacing
    assert ev("a fee of twenty-five percent (25%) of the order", "twenty-five percent ( $25 \\%$ )")
    assert ev("growth of −79.4% year on year", "-79.4%")                      # real minus sign
    assert ev("武 井 秀 喜 signed", "武井秀喜")     # CJK text printed with spaces
    assert ev("total 10.8585 and 20.0", "0.858") is False                           # a number never matches inside a longer number
    assert ev("denser than before", "Dense") is False                               # single words stay whole-word


def test_table_rows_with_an_empty_first_cell_are_kept(tmp_path):
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle
    data = [["Acct", "Department", "Budget13", "Budget14"], ["4220", "Payroll Full Time", "209.5", "184.2"], ["", "Call Company", "50.7", "71.7"],
            ["", "Weekend Call", "32.5", "31.3"], ["4300", "Training", "6.5", "6.5"]]
    t = Table(data); t.setStyle(TableStyle([("GRID", (0, 0), (-1, -1), 0.5, colors.black)]))
    SimpleDocTemplate(str(tmp_path / "t.pdf"), pagesize=A4).build([t])
    for path in ("medium", "heavy"):
        r = P.extract(dict(path=str(tmp_path / "t.pdf"), page=0, id="t"), path); txt = " ".join(r["chunks"])
        assert "Call Company" in txt and "71.7" in txt and "Weekend Call" in txt, path     # these rows used to be dropped
    h = P.extract(dict(path=str(tmp_path / "t.pdf"), page=0, id="t"), "heavy")
    assert h["tables"] and len(h["tables"][0]["rows"]) == 4                                   # all four data rows reached the SQL store
    assert "Acct=;" not in " ".join(h["chunks"]) and "Department=Call Company; Budget13=50.7" in " ".join(h["chunks"])   # blank cell is left out
