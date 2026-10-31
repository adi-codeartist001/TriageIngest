# Chapter 5: Implementation

## 5.1 Overview
The proposed pipeline was implemented in Python (PyMuPDF, Tesseract OCR, scikit-learn, rank_bm25, SQLite). It routes **each page** of a heterogeneous corpus, not each document, to one of three extraction paths under an explicit cost budget B, and writes all outputs to one hybrid index.

## 5.2 Modules
| Module | Implementation |
|---|---|
| Profiler | 11 cheap features per page from the text layer and PDF objects (word count, digit ratio, numeric-line fraction, line count, image count and area, vector-drawing count, ...). Mean cost 5.1 ms/page, 1.97 s for 387 pages (1.1 % of the heavy-everywhere cost). |
| Fast path | Direct text-layer extraction, 120-word chunks with 20-word overlap. Tables are flattened. |
| Medium path | Layout-aware table detection (PyMuPDF `find_tables`, cells rebuilt from word coordinates), markdown chunks with the header repeated every 12 rows and the nearest caption as context. |
| Heavy path | Medium table handling plus row-serialised chunks (`Col=value`) and a SQL table store; OCR for pages without a text layer (grid-line removal by morphological opening, Tesseract, table recovery from OCR lines); OCR of raster figures. |
| Router | Random-forest regressors predict, per page, the extra questions answerable under medium/heavy versus fast and the log-cost of each path. A greedy solver over the concave hull of each page's (cost, gain) options maximises predicted gain subject to extra cost <= B. Upgrades with predicted gain < 0.1 question are ignored. |
| Index | Multi-signal index fused by reciprocal-rank fusion: BM25, TF-IDF (1-2 grams), an **entity graph** (bipartite chunk-entity graph, IDF-weighted, hub entities pruned, queried with 2-hop personalised PageRank), optional dense vectors (offline LSA, or a neural sentence-transformer via `RAG_EMBEDDER=minilm`), plus SQL lookup over recovered tables. The production fusion is chosen on the calibration split. |

## 5.3 Design decisions found during implementation
1. **Mixed chunk granularity breaks lexical ranking.** First implementation emitted one chunk per table row (~15 words). Average chunk length in the mixed index fell from ~120 to ~34 words, BM25 length normalisation then pushed long fast-path chunks to rank 130, and routed recall fell *below* the all-fast baseline. Fix: pack 8 serialised rows per chunk and remove stopwords from the retrieval tokenizer. Applied to every configuration.
2. **Library extraction defect.** `find_tables().extract()` split decimal numbers (`11.0` became `110\n.`). Cells are therefore rebuilt from word centres inside each cell box.
3. **OCR needs preprocessing.** Tesseract returned unreadable text on ruled tables until long horizontal/vertical lines were removed.

# Chapter 6: Preliminary Results

## 6.1 Setup
Synthetic mixed-format corpus with ground-truth questions, generated with disjoint seeds: **calibration** 290 pages / 682 questions (router training only) and **test** 387 pages / 902 questions (45 PDFs + 9 CSVs; 148 text, 88 digital table, 31 text+table, 46 scanned text, 28 scanned table, 37 chart, 9 CSV pages). Each question's answer exists on exactly one page. Metric: answer-evidence recall, i.e. the fraction of questions for which the top-5 fused results contain a chunk with the answer, its entity and its column/label, or SQL returns the gold value. Cost: measured CPU wall-clock seconds per (page, path), single-threaded, no GPU; profiling time is included for routed configurations.

## 6.2 Uniform baselines and where each path pays off
| Pipeline | Recall | Cost (s) |
|---|---|---|
| Fast everywhere | 0.657 | 0.2 |
| Medium everywhere | 0.723 | 71.6 |
| Heavy everywhere | 0.960 | 183.1 |
| Document-level rule (synopsis-style thresholds) | 0.947 | 175.7 |

Per page type (share of questions whose evidence survives extraction, fast / medium / heavy): text 100/100/100 %; text+table 87/90/90 %; digital table 80/100/100 %; CSV 26/100/100 %; chart 0/0/99 %; scanned text 0/0/95 %; scanned table 0/0/64 %. Heavy costs 0.14 s/page on text and 0.8-1.5 s/page on charts and scans (Figure 2, `by_kind.png`).

## 6.3 Cost-quality trade-off (Figure 1, `pareto.png`)
| Extra-cost budget | Cost (s) page-level | Recall page-level | Recall doc-level | Recall random pages | Recall oracle |
|---|---|---|---|---|---|
| 15 % | 29.8 | 0.755 | 0.737 | 0.726 | 0.775 |
| 30 % | 56.7 | 0.816 | 0.786 | 0.766 | 0.845 |
| 45 % | 84.6 | 0.870 | 0.834 | - | 0.899 |
| 70 % | 134.2 | 0.943 | 0.904 | - | 0.960 |

At equal cost, page-level routing recovers 3-4 points more recall than document-level routing and 5 points more than random page selection, and stays 1.7-3 points below an oracle that knows each page's true gain and cost. The page-level router reaches 0.943 recall at 73 % of the heavy-everywhere cost (-1.7 points). The router's gain predictions rank pages well (ROC-AUC 0.974 medium, 0.979 heavy on held-out pages); cost predictions correlate with measured cost at Spearman 0.71 (medium) and 0.93 (heavy).

## 6.3b Multi-seed validation and cascade baseline (`multiseed.py`, `multiseed.csv`, `bootstrap_ci.csv`)
Router trained once on the calibration split, then evaluated on **4 independent test splits** (different seeds and documents; 216 documents, ~3,700 questions). Mean recall (std across splits) at equal extra-cost budget:

| Budget | Page-level learned | Doc-level learned | Random pages | Oracle |
|---|---|---|---|---|
| 15 % | 0.745 (0.034) | 0.727 (0.035) | 0.714 (0.039) | 0.767 |
| 30 % | 0.803 (0.031) | 0.774 (0.032) | 0.754 (0.035) | 0.835 |
| 45 % | 0.854 (0.028) | 0.818 (0.028) | 0.793 (0.031) | 0.890 |
| 70 % | 0.928 (0.022) | 0.887 (0.023) | 0.862 (0.022) | 0.953 |

Paired, document-clustered bootstrap (2,000 resamples) of the page-level advantage: over doc-level **+1.7 pts (95 % CI -0.1 to +3.5, not significant) at 15 %**, +2.9 (0.2 to 5.6) at 30 %, +3.6 (0.9 to 6.2) at 45 %, +4.2 (2.6 to 5.7) at 70 %; over random pages +3.0 to +6.7 pts, CI excludes 0 at every budget. The gap to the oracle (-2.3 to -3.6 pts) is also significant. The single-split numbers in 6.3 are therefore slightly optimistic; **use these multi-seed means in the report**.

**Cascade baseline** (run fast, cheap check on profile signals, escalate scans/charts to heavy and table-like pages to medium/heavy; pays fast cost plus escalated cost): recall 0.954 at 164 s versus heavy-everywhere 0.954 at 183 s, i.e. a simple rule saves ~10 % of cost with no measurable loss. It has no lower-cost operating point. The learned router's advantage is therefore the **budget dial**: at 126 s it gives 0.928 and at 81 s 0.854, where the cascade cannot operate. Extending the sweep to budgets 0.8-1.0 (`frontier.py`), the learned router saturates at **0.951 recall for 147 s** (it stops upgrading pages with no predicted gain), versus 0.954 at 164 s for the cascade and 0.954 at 183 s for heavy-everywhere; interpolated at the cascade's cost the learned curve gives 0.953 versus 0.954. At the high-quality end the two are indistinguishable (the learned router is ~10 % cheaper for -0.3 pts), and the learned router additionally covers the whole range below 147 s. Doc-level routing needs 175 s to reach 0.950. (An earlier draft of this section interpolated towards the heavy-everywhere endpoint and wrongly placed the cascade above the learned frontier.)

## 6.3c Off-the-shelf parser baseline (`baselines.py`)
`pymupdf4llm` (layout-aware markdown with built-in adaptive Tesseract OCR) applied uniformly to every page, standard 120-word chunking, same index and metric (no SQL store; CSV read as text):

| | Recall (test / test3) | Cost (s) |
|---|---|---|
| pymupdf4llm everywhere | 0.905 / 0.867 | 243 / 256 |
| Ours, heavy everywhere | 0.960 / 0.953 | 183 / 177 |
| Ours, cascade | 0.960 / 0.953 | 164 / 160 |

Per page type (mean of the two splits): text 100 %, digital tables 100 %, charts 93 %, scanned text 90 %, text+table 89 %, **scanned tables 14 %**, **CSV 19 %**. Our structure-preserving path is better on scanned tables (64 %, grid-line removal and table recovery) and CSV (100 %, schema-preserving serialisation) and costs 25-30 % less; the tool matches us on clean text and digital tables. Part of the gap is architectural (no table store, no header repetition in chunks) rather than parser quality, so this is a comparison of ingestion pipelines, not of OCR engines. Docling and Unstructured were not run (their models require downloads unavailable in the build environment).

## 6.3d Aggregate queries: where the SQL table store pays off (`agg_eval.py`)
Point lookups do not need SQL (6.5). Aggregates do. 60 tables (40 digital-table PDF pages, 20 CSVs of 40-200 rows) in one index, 360 questions (sum, argmax, count-above-median; gold computed from the generating data):

| Question type | RAG top-5 + *perfect* aggregating reader | SQL table store |
|---|---|---|
| sum | 0.500 | 1.000 |
| argmax | 0.758 | 1.000 |
| count above threshold | 0.517 | 1.000 |
| all (n = 360) | **0.592** | **1.000** |

The RAG column is an upper bound for chunk-only RAG (a reader that aggregates every row it was shown is at least as good as an LLM; it fails because the top-5 chunks rarely contain every row of a large table). The SQL column is an upper bound for the table store: intents are parsed by templates and tables are extracted cleanly, so it measures what the schema-preserving store *enables*, not an end-to-end text-to-SQL system, which an LLM translator would have to supply and would score lower.

## 6.4 Retriever ablation (extraction fixed to heavy; `ablate.py`, `ablation.csv`)
| Index signals | Recall@5 cal / test | MRR@10 cal / test | nDCG@10 cal / test |
|---|---|---|---|
| BM25 | 0.937 / 0.960 | 0.934 / 0.952 | 0.932 / 0.946 |
| TF-IDF | 0.937 / 0.960 | 0.814 / 0.838 | 0.843 / 0.860 |
| Dense (LSA) | 0.774 / 0.744 | 0.547 / 0.528 | 0.614 / 0.593 |
| Entity graph (PPR) | 0.937 / 0.960 | 0.930 / 0.958 | 0.930 / 0.953 |
| BM25 + TF-IDF | 0.937 / 0.960 | 0.926 / 0.947 | 0.924 / 0.942 |
| BM25 + TF-IDF + dense | 0.911 / 0.916 | 0.759 / 0.765 | 0.798 / 0.801 |
| **BM25 + TF-IDF + graph (selected on cal)** | 0.937 / 0.960 | 0.935 / 0.959 | 0.934 / 0.953 |
| All four | 0.937 / 0.960 | 0.928 / 0.949 | 0.928 / 0.946 |

Recall@5 saturates at the extraction ceiling (0.960): evidence lost at extraction cannot be retrieved, so **extraction routing, not retrieval, is the bottleneck**; index signals only change ranking quality (MRR/nDCG). The entity graph is the strongest single signal and the best fusion partner. Dense LSA vectors are weak on this entity/number-centric corpus and degrade fusion; a neural embedder was not evaluated because model downloads were unavailable in the build environment (supported through `RAG_EMBEDDER=minilm`, untested here).

## 6.5 Findings and honest limits
- The synopsis hypothesis (accuracy near heavy at cost near cheap) is **only partly confirmed**: in this corpus ~30 % of pages are scans or charts, only OCR recovers them, and OCR dominates heavy cost. Savings are therefore proportional (e.g. 0.870 recall for 46 % of the cost), not near-free.
- The SQL route returned correct values for 3-17 % of questions but added **no questions beyond chunk retrieval** (hybrid recall equals chunk recall in every configuration). Its expected benefit is on aggregate queries (sum, average, filter), which are not yet evaluated.
- Known limitation (documented by `tests/test_core.py` and `linepx_check.py`): rule removal treats straight runs of >= 40 px (200 dpi) as table rules, which also erases strokes of fonts above ~18 pt. Raising the threshold to 100 px protects large fonts but lowers scanned-table recall from 0.643 to 0.571 (rotated scans break long straight runs), so a deskew step is needed to remove the trade-off. The measured corpus uses 9-11 pt text and is unaffected.
- Scanned tables remain the weakest case (64 % even on the heavy path), limited by OCR digit errors.
- Limitations: the corpus is synthetic with templated factoid questions; the metric is evidence recall, not LLM answer accuracy; single generator (templated pages); Tesseract on CPU; each (page, path) was extracted once and routed configurations were assembled from the measured per-page times.

## 6.6 Remaining work
Neural dense embeddings; vision-model path for diagrams; evaluation on real public benchmarks (TEDS, CER, parse F1); LLM answer generation (EM/F1, faithfulness); aggregate-query evaluation of the SQL route; multi-seed confidence intervals.
