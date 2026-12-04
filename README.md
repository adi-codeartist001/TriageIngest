# TriageIngest: Cost-Aware Heterogeneous Data Ingestion for RAG

Page-level, learned, budget-constrained routing between three extraction paths
(fast text / medium layout-aware tables / heavy OCR + row-bound tables + SQL) into one hybrid index
(BM25 + TF-IDF + entity graph (PPR) fused by RRF, plus a SQL table store), followed by LLM answer generation (Groq).

Supported inputs: PDF (digital and scanned), PNG/JPG/TIFF/BMP images, CSV, TSV, XLSX (one unit per sheet), DOCX
(paragraphs + native tables), TXT, MD.

## Quick start

```bash
sudo apt install tesseract-ocr            # Windows: install Tesseract and add it to PATH
pip install -r requirements.txt
echo "GROQ_API_KEY=your_key" > .env       # optional, for LLM answers; extra keys: GROQ_API_KEY_2=... (other accounts)
bash demo.sh                              # live demo: routing of one PDF, then a mixed-format folder + questions
pytest tests -q                           # 21 tests + 1 known-limitation xfail
```

Your own documents:

```bash
export PYTHONPATH=src:scripts
python src/rag_ingest.py ingest ./my_docs --budget 0.3 --out store     # route every page under 30% of the heavy extra cost
python src/rag_ingest.py query store "What is the Revenue of X in Table T12?" --llm
```

## Layout

| Path | What it is |
|---|---|
| `src/pipeline.py` | format detection, profiler (11 features), the three extraction paths, hybrid index, SQL store |
| `src/router.py` | learned gain/cost predictor (random forest) + budgeted greedy planner (multiple-choice knapsack) |
| `src/generate.py` | Groq LLM answer generation, multi-key fallback, response cache, EM / F1 / faithfulness metrics |
| `src/rag_ingest.py` | CLI: `train`, `ingest <folder> --budget`, `query <store> "question" [--llm]` |
| `scripts/gen_corpus.py` | synthetic mixed corpus with exact page-level QA, writes `manifest.json` + `truth.json` |
| `scripts/run_bench.py` | calibrate on `data/cal`, evaluate every routing config on `data/test` |
| `scripts/answer_eval.py` | end-to-end RAG: config -> retrieval -> LLM answer -> EM / F1 / faithfulness |
| `scripts/extraction_quality.py` | CER / WER (OCR), TEDS and cell F1 (tables), parse F1, per path and page type |
| `scripts/embed_compare.py` | MiniLM (neural) vs LSA dense retrieval, alone and fused with the production retriever |
| `scripts/cost_report.py` | regret vs oracle, seconds per 1,000 pages, share of pages per path |
| `scripts/ablate.py`, `agg_eval.py`, `baselines.py`, `frontier.py`, `multiseed.py` | retriever ablation, aggregate SQL test, pymupdf4llm baseline, budget frontier, 4-split CIs |
| `scripts/demo.py`, `scripts/make_demo_docs.py`, `demo.sh` | live demo |
| `paper/` | research papers (IEEE, ACL), deck, and the 4-split paper experiments (`paper/results/`) |
| `results/tables/`, `results/figures/` | results of the scripts above (see `RESULTS.md`) |

## Run on REAL documents (OHR-Bench)

```bash
pip install huggingface_hub pyarrow
python scripts/real_data.py ohr --docs 60          # picks 60 real PDFs + questions -> data/real_cal, data/real_test (downloads ~200 MB)
python scripts/real_eval.py                        # reads every page 3 ways (10-30 min the first time, then cached), runs every setup
python scripts/real_eval.py --llm --n 60           # same, plus Groq LLM answers for 60 questions per setup
python scripts/real_eval.py --inspect "FILE.pdf#3" # open one page: features, router guess, what each path read, the questions, ground truth
```

If the table-extraction code changes after a cache was built, update it without redoing the OCR of scanned pages:
`python scripts/refresh_cache.py real_cal real_test` (add `--dry-run` to only count the pages that would change).

Results go to `results/real/real/`: `report.md` (start here), `summary.csv`, `pages.csv` (every page), `questions.csv` (every question),
`answers.csv` (with `--llm`). Two routers are compared: one trained on the real calibration documents and one trained only on the
synthetic corpus (does it transfer?).

## Reproduce all results (test split)

```bash
export PYTHONPATH=src:scripts
python paper/extract_resumable.py cal 100000 && python paper/extract_resumable.py test 100000   # extraction cache, ~2 min each
python scripts/run_bench.py && mv results.csv per_kind.csv kind_truth.csv results/tables/        # routing benchmark (~80 s)
python scripts/cost_report.py                                                                    # regret, latency, path shares
python scripts/extraction_quality.py                                                             # CER / TEDS / cell F1 (~2.5 min)
python scripts/embed_compare.py                                                                  # MiniLM vs LSA (~3 min)
python scripts/answer_eval.py --n 150 --configs uniform_heavy,uniform_fast,page_learned@30,page_learned@15   # LLM, ~600 calls
cd results/tables && python ../../scripts/plot.py && mv pareto.png by_kind.png ../figures/
```

`data/test/truth.json` comes from `python scripts/gen_corpus.py <dir> 2 45 9` (it reproduces `data/test` exactly;
`manifest.json` is byte-identical). The 4-split, confidence-interval results used in the papers are in `paper/results/`
(`paper/README.md`); `results/tables/multiseed*.csv` and `ablation.csv` are from an older environment.

## Notes

- Costs are wall-clock CPU seconds on 2 cores, no GPU (GPU-hours = 0). Each (page, path) is extracted once and cached;
  routed configurations are assembled from the cache using the measured per-page times.
- The corpus is synthetic, so results are controlled-environment results. Real-document validation is in progress.
- Groq free tier (Dec 2026): 8,000 tokens/min and 200,000 tokens/day per account and model, ~1,300 tokens per answer.
  `answer_eval.py` caches every answer (`results/llm/cache.jsonl`), so an interrupted run resumes for free.
