# Results (test split, 2026-12-04)

Synthetic test split: 387 pages / units (45 PDFs + 9 CSVs), 902 questions, each answerable from exactly one page.
Router trained on the separate calibration split (290 pages). CPU only (2 cores), so GPU-hours = 0.
Every number below is in `results/tables/` and is produced by the scripts named in each heading.

## 1. End-to-end RAG answer accuracy (`answer_eval.py` -> `answer_eval.csv`)

The LLM is Groq `qwen/qwen3.8-27b` at temperature 0, with the same prompt and top-5 chunks plus the SQL lookup for every
config, so only the ingestion path differs. 148 questions, stratified by page type.

| Ingestion config | Extraction time | Evidence retrieved | Answer correct (EM) | Token F1 | "Not found" | Hallucinated |
|---|---|---|---|---|---|---|
| Fast everywhere | 0.2 s | 67.6% | 67.6% | 67.6% | 27.0% | 0.0% |
| Routed, 15% budget | 22.9 s | 77.0% | 77.0% | 77.0% | 19.6% | 0.0% |
| Routed, 30% budget | 42.0 s | 79.1% | 78.4% | 78.4% | 18.2% | 0.0% |
| Heavy everywhere | 165.8 s | 92.6% | 93.2% | 93.2% | 4.1% | 0.7% |

Answer accuracy follows evidence recall closely: when the evidence is retrieved, the LLM answers correctly 94-98% of the time.
Extraction, not generation, is the bottleneck. Most wrong answers are a value read from the wrong cell of a table that was
flattened into text. That happened 8 times with fast-only and 4 times with heavy. This is the "table flattening" loss the
synopsis set out to fix. The faithfulness check (is the answer in the retrieved context?) passes for 99-100% of answers.

## 2. Structural fidelity (`extraction_quality.py` -> `extraction_quality.csv`)

| Page type | Metric | Fast | Medium | Heavy |
|---|---|---|---|---|
| Scanned text, normal 150 dpi (35 pages) | CER | 1.000 (nothing read) | 1.000 | **0.000** |
| Scanned text, poor 100 dpi (11) | CER | 1.000 | 1.000 | 0.087 |
| Scanned tables, normal (18) | CER / TEDS | 1.000 / 0 | 1.000 / 0 | **0.004 / 0.987** |
| Scanned tables, poor (10) | CER / TEDS | 1.000 / 0 | 1.000 / 0 | 0.661 / 0.000 |
| Digital tables (88) | TEDS | 0 (no structure) | 0.466 | 0.466 |
| CSV (9) | TEDS | 0 | 1.000 | 1.000 |
| Charts (37) | parse F1 | 0.653 | 0.653 | **0.834** |
| All pages | parse F1 | 0.776 | 0.776 | **0.962** |

When PyMuPDF detects a digital table, the result is perfect (TEDS = 1.0), but it detects only 49% of them. The other values
survive as plain text, without row and column binding. Poor 100 dpi scanned tables are the hard failure case: OCR garbles
the header, so no table is recovered.

## 3. Routing quality and cost (`run_bench.py` + `cost_report.py` -> `results.csv`, `cost_report.csv`)

| Config | Evidence recall | Regret vs oracle | Seconds per 1,000 pages | Pages fast / medium / heavy |
|---|---|---|---|---|
| Fast everywhere | 0.657 | | 0.5 | 100 / 0 / 0 % |
| Heavy everywhere | 0.938 | | 428 | 0 / 0 / 100 % |
| Page-level routed, 15% | 0.757 | 0.008 | 59 | 80 / 9 / 11 % |
| Page-level routed, 30% | 0.800 | 0.008 | 109 | 76 / 9 / 16 % |
| Page-level routed, 70% | 0.890 | 0.012 | 272 | 66 / 9 / 25 % |
| Document-level routed, 30% | 0.793 | 0.016 | 120 | 31 / 19 / 50 % |
| Random pages, 30% | 0.746 | 0.062 | 123 | |

Router diagnostics: AUC 0.976 (medium gain) and 0.988 (heavy gain); cost Spearman 0.94. The page router stays within
about 1 point of the oracle at every budget. The 4-split confidence intervals are in `paper/results/`.

## 4. Dense retrieval: neural vs LSA (`embed_compare.py` -> `embedding_comparison.csv`)

| Retriever (heavy extraction fixed) | Recall@5 (test) | MRR@10 | nDCG@10 |
|---|---|---|---|
| BM25 + TF-IDF + entity graph (production) | **0.938** | **0.934** | **0.929** |
| + LSA dense | 0.938 | 0.914 | 0.914 |
| + MiniLM dense | 0.937 | 0.888 | 0.894 |
| LSA alone | 0.655 | 0.482 | 0.539 |
| MiniLM alone | 0.379 | 0.262 | 0.305 |

The questions hinge on exact names, codes and numbers, which neural sentence embeddings handle poorly. Adding either dense
signal hurts ranking, so the production retriever stays sparse plus graph. The same choice is made on the calibration split.

## 5. Formats

PDF (digital and scanned), PNG/JPG/TIFF images (routed like scans, so they get OCR), CSV, TSV, XLSX (one unit per sheet),
DOCX (paragraphs plus native tables) and TXT/MD. See `tests/test_formats_and_generation.py` and `bash demo.sh`.

## Limits (state these honestly)

- The data is synthetic. Real-document validation is in progress (the team is collecting real PDFs and QA).
- The router was trained only on PDF and CSV pages. On new formats it falls back to its features. For example, DOCX
  stayed on the fast path in the demo, but its answers were still correct from the flattened text.
- There is no vision model for charts. They get OCR plus the caption only.
- The SQL store answers point lookups only. The aggregate test (`agg_eval.py`) uses oracle queries.
- The LLM evaluation covers 148 questions × 4 configs, limited by the Groq free tier. Confidence intervals at this size are
  about ±5 points.

## 6. Real-document improvement experiments (2026-12-05; details in `IMPROVEMENT_LOG.md`)

Dev = `real_cal` + `real_test` (tuning allowed); held-out = `real2`, `real3` (60 documents, 506 questions, used once). Every change is a switch that is OFF by default, so all numbers in sections 1-5 are unchanged.
Accept rule (fixed beforehand): dev CI must exclude 0, no significant loss, synthetic unchanged, tests green. **No change passed it**, so the default system is unchanged and the rows below are declared ablations.

| ablation (switch) | dev result | held-out result (pooled real2+real3) | claim |
|---|---|---|---|
| guard (`guard`) | no change (21 pages differ, 0 questions) | identical | no effect |
| text-overlap router labels (`--labels text`) | routed@0.15 +.065 [0, .149], AUC .688 vs .691 | routed@0.3 +.027 [-.005, +.067], regret .067 -> .041 | suggestive, not significant |
| page heading + document title prefix (`headprefix,doctitle`) | hit@10 +.018 [+.004, +.033]; recall n.s. | recall heavy +.022 [+.004, +.048], routed@0.3 +.018 [+.004, +.037] (significant); per split n.s. | best candidate; changes synthetic fast-path recall |
| table caption below table (`caption`) | hit@10 +.004 [0, .011] | identical | no effect |
| OCR psm 3 (`ocrpsm3`) | parse F1 +.091 [+.028, +.126]; recall n.s. | parse F1 real3 +.074 (sig.), real2 +.051 (n.s.); recall +.018 [0, +.041] at 30% | better OCR text, +12-20% OCR time |
| 300 dpi OCR / deskew | no effect | not run | rejected |
| MiniLM / bge-small / e5-small dense (fastembed) | hit@5 +.007 / -.007 / +.022, all n.s. | not run | inconclusive; embedding is slow on CPU |
| LLM text-to-SQL (`llmsql`) | 2 of 139 answered by SQL, recall unchanged | not run | no effect |

What we can say: on 506 held-out real questions, adding the page heading and document title to every chunk raised end-to-end recall by about 2 points (95% CI excludes 0 when both splits are pooled) at no extra time. What we cannot say:
that it was accepted by our pre-registered rule (its dev interval included 0), that the router labels or OCR change helps (intervals include 0), or anything about vision models, LLM text-to-SQL or dense retrieval on held-out data (not run).
