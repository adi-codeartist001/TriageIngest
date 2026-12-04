"""Build demo_docs/: one folder with every supported format, for the live end-to-end demo (demo.sh).
Two real benchmark PDFs from the test split (scanned pages, tables, charts) plus small XLSX, DOCX, PNG (a scanned memo),
TXT and CSV files written here, so the audience sees format detection, routing and answers across formats.
  python scripts/make_demo_docs.py [outdir]"""
import sys, shutil, pathlib
import pymupdf, openpyxl, docx


def main(out="demo_docs"):
    out = pathlib.Path(out); out.mkdir(exist_ok=True)
    for f in ("doc2_037.pdf", "doc2_013.pdf"): shutil.copy(pathlib.Path("data/test") / f, out / f)
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "Zone4"
    for r in [["Entity", "Revenue", "Exports"], ["Vanapur", 4210.5, 318.2], ["Kalagarh", 1875.25, 96.4], ["Sarnagar", 902.0, 41.75]]: ws.append(r)
    wb.save(out / "district_finance.xlsx")
    d = docx.Document(); d.add_heading("Quarterly review of the Iyer Trust", 1)
    d.add_paragraph("In 2025 the Iyer Trust approved a budget of Rs 73.9 crore for Project Udaan-41.")
    d.add_paragraph("Table T9001: staffing by district")
    t = d.add_table(rows=3, cols=3)
    for i, row in enumerate([["Entity", "Staff", "Coverage"], ["Mehrapur", "214", "88.5"], ["Josiganj", "97", "61.2"]]):
        for j, v in enumerate(row): t.cell(i, j).text = v
    d.save(out / "iyer_trust_review.docx")
    p = pymupdf.open(); pg = p.new_page()
    pg.insert_text((60, 120), "SCANNED MEMO - Bose Commission", fontsize=16)
    pg.insert_text((60, 160), "The Bose Commission recorded 551.3 thousand beneficiaries", fontsize=13)
    pg.insert_text((60, 182), "under Project Setu-88 during 2023.", fontsize=13)
    pg.get_pixmap(dpi=150).save(str(out / "scanned_memo.png"))
    (out / "field_notes.txt").write_text("Field notes. The Rao Council approved a budget of Rs 245.6 crore for Project Harit-12 in 2022.\n")
    (out / "T9100.csv").write_text("Entity,Rainfall,Yield\nMunagar,812.4,33.1\nTiwal,640.9,28.7\nDhapur,1033.6,41.2\n")
    print("wrote", sorted(x.name for x in out.iterdir()))


if __name__ == "__main__": main(*sys.argv[1:])
