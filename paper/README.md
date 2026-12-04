# Research paper: TriageIngest

**IEEE version (2026-12-03): `ieee/TriageIngest_IEEE.pdf`**, 13 pages in the IEEE conference template. It follows the structure of the reference paper the team chose (research questions, per-paper related work, research gap section, comparison with prior work after each result). See `ieee/README.md`.

**ACL version (2026-12-03): `acl/TriageIngest_ACL.pdf`**, in the official ACL template. It has 8 pages of main text plus an appendix, clickable reference links, one display equation, and new analyses from our own runs. See `acl/README.md`. The two Word versions below are the older college-format drafts.

There are two older versions of the paper:

- `TriageIngest_Research_Paper.docx` / `.pdf` is the submission version: 6 pages, 5 figures, 5 tables, 5 equations and 9 references (the eight reviewed papers plus Adaptive-RAG). Build it with `cd build && node short.js ../TriageIngest_Research_Paper.docx`.
- `TriageIngest_Research_Paper_Extended.docx` / `.pdf` is the full version: 15 pages, 9 figures, 11 tables, 13 equations and 24 references. It's useful for the viva, the project report or a reviewer who asks for details. Build it with `cd build && node build.js ../TriageIngest_Research_Paper_Extended.docx`.

Both versions use the same results and the same verified numbers. Every number in the text is read from `facts.json`, which `facts.py` computes from `results/`. Nothing is typed in by hand.

## Presentation

`TriageIngest_Presentation.pptx` / `.pdf` is the 14-slide deck (v2, 2026-12-02), restructured to the college review format: Cover, Table of Contents, About the Project, Literature Review (two comparison tables + Research Gaps G1–G5), Proposed Methodology (step-by-step diagram), Work Done (about 70%: steps with the gap each fills, then gap → what we built → measured result), Work in Progress (remaining 30%, with a progress bar), Results (2 slides), Conclusion, Thank You. Same design as the teammate's deck (kept in `presentation/original_teammate_deck.pptx`).

The methodology diagram is drawn with native, editable PowerPoint shapes (no image). Every number still comes from `facts.json`. `presentation/edit_deck_v2.py` and `build_deck_v2.sh` rebuild v2 from the previous 12-slide version (`presentation/TriageIngest_Presentation_v1_12slides.pptx`); `edit_deck.py` and `build_deck.sh` record how v1 was made from the teammate's deck. The slide charts are larger-font versions of the paper figures (`figures_slides.py` writes them to `figures/slides/`).

## Where the numbers come from

All results come from one fresh run of the code in `src/` and `scripts/` (commit `d6ed6aa`). That code was not modified. The scripts in this folder only call it.

| Script | What it does |
|---|---|
| `extract_resumable.py` | Runs all three paths on every page of a split and writes `data/<split>/cache.pkl`, in the same format `run_bench.load()` expects. It works in batches so it survives short command time limits. |
| `experiments.py` | Runs every configuration on the four test splits: uniform paths, the document-level rule, the cascade, page-level routing with the RF / GBT / ridge routers, document-level learned routing, random pages and the oracle, over budgets from 3% to 100%. It then computes the bootstrap CIs and router diagnostics. |
| `baseline_resumable.py` | Resumable driver for `scripts/baselines.py` (PyMuPDF4LLM everywhere) on the test and test3 splits. |
| `linepx_one.py` | `scripts/linepx_check.py` for one threshold at a time. |
| `analysis.py` | Equal-cost comparison, budget adherence, cost needed to reach a recall target, routing by page type and the parser comparison. |
| `figures_arch.py`, `figures.py` | Figure 1 (methodology) and Figures 2–9 (results). |
| `facts.py` | Every number quoted in the paper, written to `facts.json`. |
| `build/` | Node scripts that write the .docx files (`short.js` for the submission version, `build.js` for the extended one). |

The retriever ablation (`scripts/ablate.py`) and the aggregate test (`scripts/agg_eval.py`) were run unchanged. Their outputs are in `results/`.

## Reproduce

```bash
pip install -r requirements.txt "pymupdf4llm==1.28.2"   # pymupdf4llm 2.0 is an empty package; it must match PyMuPDF 1.28.x
for s in 3 4 5; do python scripts/gen_corpus.py data/test$s $s 45 9; done
export PYTHONPATH=src:scripts:paper
for s in cal test test3 test4 test5; do python paper/extract_resumable.py $s 100000; done
for s in test test3 test4 test5; do python paper/experiments.py run $s 100000; done
python paper/experiments.py summarize && python paper/analysis.py
python paper/baseline_resumable.py test 100000 && python paper/baseline_resumable.py test3 100000
cd paper && python figures_arch.py && python figures.py && python facts.py && cd build && node short.js ../TriageIngest_Research_Paper.docx && node build.js ../TriageIngest_Research_Paper_Extended.docx
```

Run environment: Python 3.10, PyMuPDF 1.28.2, Tesseract 4.1.1, scikit-learn 1.7.2, two cores of an Intel Core i5-12450H, no GPU.

## Differences from `reports/REPORT_CH5_CH6.md`

The fresh run differs from the earlier report because the library versions changed. With PyMuPDF 1.28.2, table detection is about 7× faster (heavy path about 20 ms per text page, against about 140 ms before). It also misses some digital tables (91% evidence survival instead of 100%).

As a result, heavy extraction everywhere scores 0.936 for 162 s (earlier: 0.954 for 183 s), and page-level routing beats document-level routing by only 0.8–1.8 points, which is not significant (earlier: +2.9 to +4.2, significant). The paper reports the fresh numbers and gives the earlier ones as a sensitivity result in Section 6.10.

Some files in `results/tables/` mix runs. For example, `multiseed.csv` holds an old single-split run with heavy at 1,043 s. Use `paper/results/` for anything you quote.
