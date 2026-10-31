# Cost-Aware Heterogeneous Data Ingestion for RAG

Page-level, learned, budget-constrained routing between three extraction paths
(fast text / medium layout-aware / heavy OCR + structure-preserving) into one hybrid index
(BM25 + TF-IDF fused by RRF, plus a SQL table store).

## Files
- `gen_corpus.py`  synthetic mixed-format corpus with ground-truth QA (text, digital tables, scans, charts, CSV)
- `pipeline.py`    profiler, 3 extraction paths, hybrid index, evidence checker
- `router.py`      learned gain/cost predictor + budget-constrained greedy planner
- `run_bench.py`   calibrate on `data/cal`, evaluate on `data/test`, writes results.csv / per_kind.csv / kind_truth.csv / meta.json
- `ablate.py`      retriever ablation (BM25 / TF-IDF / dense / entity-graph / fusions), fusion chosen on cal split, reported on test
- `multiseed.py`   4-split evaluation, cluster-bootstrap CIs, cascade baseline (needs gen_corpus for data/test3..5, seeds 3 4 5)
- `plot.py`        pareto.png and by_kind.png from the csv files
- `demo.py`        terminal demo (rich): page-by-page routing of one mixed PDF, fast-only vs routed answers
- `REPORT_CH5_CH6.md`  draft report chapters with the measured numbers

## Run
```bash
sudo apt install tesseract-ocr        # Windows: install Tesseract and add it to PATH
pip install -r requirements.txt rich
python gen_corpus.py data/cal 1 30 6   # outdir seed n_pdf_docs n_csv
python gen_corpus.py data/test 2 45 9
python run_bench.py                     # first run extracts + caches (~5 min), later runs ~1 min
python ablate.py
for s in 3 4 5; do python gen_corpus.py data/test$s $s 45 9; done
python multiseed.py                     # ~15 min
python plot.py
python demo.py                         # run once before the presentation (trains router.pkl)
```

## Notes
- Costs are measured CPU wall-clock seconds (no GPU). Each (page, path) is extracted once and cached;
  routed configurations are assembled from the cache using the measured per-page times.
- Corpus is synthetic, so results are controlled-environment results; swap real PDFs into `data/` for real-data runs.