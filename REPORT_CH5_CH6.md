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
| Index | BM25 and TF-IDF (1-2 grams) fused by reciprocal-rank fusion, plus SQL lookup over recovered tables. |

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

## 6.4 Findings and honest limits
- The synopsis hypothesis (accuracy near heavy at cost near cheap) is **only partly confirmed**: in this corpus ~30 % of pages are scans or charts, only OCR recovers them, and OCR dominates heavy cost. Savings are therefore proportional (e.g. 0.870 recall for 46 % of the cost), not near-free.
- The SQL route returned correct values for 3-17 % of questions but added **no questions beyond chunk retrieval** (hybrid recall equals chunk recall in every configuration). Its expected benefit is on aggregate queries (sum, average, filter), which are not yet evaluated.
- Scanned tables remain the weakest case (64 % even on the heavy path), limited by OCR digit errors.
- Limitations: the corpus is synthetic with templated factoid questions; the metric is evidence recall, not LLM answer accuracy; one seed; Tesseract on CPU; each (page, path) was extracted once and routed configurations were assembled from the measured per-page times.

## 6.5 Remaining work (about 40 %)
Graph index; evaluation on real public benchmarks (TEDS, CER, parse F1); LLM answer generation (EM/F1, faithfulness); aggregate-query evaluation of the SQL route; multi-seed confidence intervals; a vision-model path for diagrams.
