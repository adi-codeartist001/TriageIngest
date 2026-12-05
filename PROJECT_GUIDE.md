# Project Guide: Cost-Aware Heterogeneous Data Ingestion for RAG

Audience: team members who will write the research paper and build the presentation.
Read top to bottom once. Sections 1-3 explain the problem, 4-7 explain what we built and how it works,
8-9 explain how we measured it and what we found, 10-12 tell you how to turn it into a paper and a PPT.
Every number below comes from `REPORT_CH5_CH6.md`, `results.csv`, `multiseed_summary.csv`, `bootstrap_ci.csv`,
`ablation.csv` in this repo. Re-check against those files before putting a number in the paper.

---------------------------------------------------------------------------------------------------

## 1. Background: what RAG is

A Large Language Model (LLM) only knows what was in its training data. It does not know a company's private PDFs,
reports or spreadsheets. Retrieval-Augmented Generation (RAG) fixes this in three stages:

1. **Ingestion** (done once, offline): read the documents, cut them into chunks, store them in a searchable index.
2. **Retrieval** (per question): search the index and fetch the few chunks most relevant to the question.
3. **Generation** (per question): give the LLM the question plus the retrieved chunks; it writes the answer from them.

The answer can never be better than the chunks retrieved, and the chunks can never be better than what ingestion
extracted. **Ingestion quality is therefore an upper bound on the whole system.** Our project is about ingestion.

Key terms:
- **Chunk**: a short piece of text (here about 120 words) that is the unit of search.
- **Index**: the data structure used to find chunks fast (BM25, TF-IDF, embeddings, a graph, a SQL table).
- **OCR**: Optical Character Recognition. Reads text out of an image. Needed for scanned pages.
- **Extraction path**: the method used to turn a page into chunks.

## 2. The problem

Real document collections are *heterogeneous*: one corpus mixes clean text, PDFs with tables, scanned pages (pure
images, no text layer), charts, and spreadsheets/CSVs. Two failures occur with the usual approach:

1. **Information loss.** A text-only reader flattens a table into a string of words, so the link between a number and
   its row and column is lost ("which column was 412.3 in?"). On a scanned page it returns nothing at all. On a chart
   it returns only the caption.
2. **Cost.** The methods that avoid information loss (layout-aware table parsing, OCR) are far slower, in our measurements
   heavy costs 183 s versus 0.2 s for fast over the same 387 test pages. Running them on every page of a large corpus is wasteful,
   because most pages (clean text) do not need them.

So there is a trade-off: accuracy versus ingestion cost. Nobody wants to pay the maximum price for every page, and nobody
wants to lose the content of the hard pages.

### Formal problem statement (from the synopsis)
Given a corpus D = {d1..dn} of mixed-format documents, a set of extraction configurations C (from cheap text-only to heavy
structure-preserving), and a total ingestion cost budget B, find an assignment f: D -> C that maximises downstream
answer accuracy and structural fidelity subject to total cost <= B.

This is a budgeted assignment problem (a multiple-choice knapsack): choose one option per item to maximise value under a
cost limit. That framing is the heart of the paper.

### Research gaps we address (synopsis Section 2.2)
- Few pipelines handle text, tables, PDFs and images in one ingestion stage.
- Ingestion quality is rarely measured separately from downstream answer quality.
- Table flattening hurts multi-hop and numerical questions.
- Nobody reports ingestion *cost* together with fidelity and accuracy on the same axes.
- Nobody adaptively sends simple documents to a cheaper path.

## 3. Our idea in one paragraph

Look at each page cheaply (the **profiler**, about 5 ms per page) and decide which of three extraction paths (**fast**,
**medium**, **heavy**) it deserves. The decision is made by a **learned router** that predicts, per page, how much
evidence each upgrade would recover and how much it would cost, then spends a user-chosen budget on the upgrades with the
best gain per second. All three paths write into the same **hybrid index**, so retrieval and generation do not care which
path produced a chunk. We then measure the accuracy/cost trade-off against uniform and rule-based baselines.

### Where we went beyond the synopsis (important for the paper's novelty claim)
| Synopsis | What we built |
|---|---|
| Route per **document** using thresholds | Route per **page** (a 10-page report may have 8 text pages and 2 scans) |
| Thresholds calibrated on a small labelled sample | A **random-forest model** learns gain and cost from a calibration run |
| Cost-aware escalation | An explicit **budget B** solved by a greedy algorithm over the (cost, gain) options of each page |
| Vector + SQL + graph index | BM25 + TF-IDF + **entity graph** (personalised PageRank) + SQL; dense tested as LSA |

## 4. System architecture

```
 PDF page / CSV  --->  PROFILER (11 cheap features, ~5 ms)  --->  ROUTER  --->  one of:
                                                                              fast | medium | heavy extraction
                                                                                   |
                                                                                   v
                                                                chunks + tables  --->  HYBRID INDEX
                                                                                       (BM25, TF-IDF, entity graph, SQL)
                                                                                                |
                                                          question --> retrieve top-k --> (LLM generation: future work)
```

### 4.1 Profiler (`pipeline.py: profile`)
Computes 11 features from the PDF text layer and page objects without running OCR:
`n_words, digit_ratio, num_tok_frac, num_line_frac, n_lines, n_imgs, img_area, n_draw, has_text, fmt_csv, avg_word_len`.
Meaning: a page with no words and a large image is probably a scan; many numeric lines suggest a table; an image with
a caption suggests a chart; many vector drawings suggest a figure. Measured profiler cost: 5.1 ms/page, 1.97 s for 387
pages, which is 1.1 % of the heavy-everywhere cost.

### 4.2 The three extraction paths (`pipeline.py: extract`)
| Path | What it does | Good at | Fails at |
|---|---|---|---|
| **fast** | Read the text layer, 120-word chunks with 20-word overlap | Plain text | Tables are flattened; scans and charts give nothing |
| **medium** | Layout-aware table detection (PyMuPDF `find_tables`); table rebuilt from word coordinates; output as markdown with the header repeated every 12 rows and the nearest caption as context | Digital tables | Scans and charts |
| **heavy** | Medium handling plus: row-serialised chunks (`Column=value`) so each value stays bound to its column, a SQL table store, and OCR (grid-line removal, Tesseract, table recovery) for scanned pages and chart images | Everything, including scans and charts | Slow; scanned tables still lose accuracy to OCR digit errors |

CSV files are handled by the same three paths (fast = raw text, medium = markdown, heavy = row-serialised + SQL).

### 4.3 Hybrid index (`pipeline.py: Index, SqlStore`)
Several ranked lists are produced for a query and fused with **reciprocal rank fusion** (score = sum of 1/(60+rank)):
- **BM25**: classic keyword scoring.
- **TF-IDF** with 1-2 grams.
- **Entity graph**: bipartite graph chunk <-> entity (capitalised names, codes like T1234). Edge weight is IDF; entities in
  more than 3 % of chunks are dropped as hubs. A query seeds its entities, and 2-hop personalised PageRank scores chunks.
  Idea: link related facts across chunks.
- **Dense vectors** (optional): offline LSA by default; a neural sentence-transformer is supported via
  `RAG_EMBEDDER=minilm` but was never evaluated.
- **SQL store**: tables recovered by the heavy path are placed in SQLite and looked up by (entity, column).

The default fusion is **BM25 + TF-IDF + graph**, chosen on the calibration split by `ablate.py`, not on test.

### 4.4 Learned router (`router.py`)
Training data comes from a **calibration run**: for every calibration page we actually run all three paths and record
(a) how many ground-truth questions each path can answer from that page's own output, and (b) the measured seconds.
- Gain G[page, path] = questions answered under that path minus questions answered by fast.
- Four random-forest regressors (300 trees) predict gain(medium), gain(heavy), log-cost(medium), log-cost(heavy)
  from the 11 profile features. Fast cost is a constant (mean).
- Predictions are made monotone (heavy gain >= medium gain; costs ordered).
- **Planner** (`plan`): for each page build upgrade edges fast->medium, medium->heavy (or fast->heavy), each with
  ratio = gain / extra cost; sort all edges by ratio; apply upgrades greedily while the total extra cost stays <= B. Upgrades with
  predicted gain < 0.1 question are ignored as regressor noise. This is the standard greedy method for a multiple-choice
  knapsack, using the concave hull of each page's options.
- The **budget** is expressed as a fraction of the "heavy minus fast" extra cost (15 %, 30 %, 45 %, 70 %). Turning that dial
  gives the cost/accuracy curve.

## 5. The experimental data (`gen_corpus.py`)

We have no labelled real-world mixed corpus with exact answer locations, so we generate a **synthetic corpus**. Every page
contains 1-3 "needle" questions whose answer exists on that page only, so the effect of each path on each page is exactly
measurable.

Page kinds: `text`, `table` (digital, with or without grid lines), `mixed` (text + table), `chart` (bar chart image + caption),
`scan_text`, `scan_table` (page rendered to an image with noise, blur, tilt, JPEG compression; 30 % are poor quality), `csv`.
Document types control the mix (narrative, financial, scan_archive, mixed). Names, codes and numbers are random and unique,
so retrieval cannot succeed by guessing.

Splits (disjoint documents, different random seeds):
- `data/cal` (seed 1): 290 pages, 682 questions. **Only** used to train the router and select the fusion.
- `data/test` (seed 2): 387 pages, 902 questions. Headline single-split evaluation.
- `data/test3, test4, test5` (seeds 3-5): extra splits for the multi-seed study. Together with `test`, 216 documents and
  about 3,700 questions. (Generated by `gen_corpus.py`, not checked into git.)

## 6. Metrics: what is measured and how

- **Evidence recall (the main metric).** A question counts as answered if, among the top 5 retrieved chunks, one contains
  the answer value AND the entity AND the column/label (the `keys` of the question), or SQL returns the gold value. This tests
  whether the right *bound* fact survived extraction and was retrievable. It is not LLM answer accuracy.
- **Cost.** Measured CPU wall-clock seconds per (page, path), single-threaded, no GPU. Routed configurations include profiler time.
  Each (page, path) is extracted once and cached; a routed plan is assembled from cached results using the measured per-page times.
- **MRR@10, nDCG@10**: ranking quality of the retriever.
- **Router quality**: ROC-AUC of gain predictions (0.974 medium, 0.979 heavy), Spearman of predicted vs measured cost
  (0.71 medium, 0.93 heavy).
- **Oracle gap**: a planner that knows each page's true gain and true cost, spending the same extra seconds.
- **Confidence intervals**: paired bootstrap, resampling whole documents (not questions) 2,000 times, because questions from
  one document are not independent.

## 7. Baselines compared
1. **Uniform fast / medium / heavy**: the two uniform baselines named in the synopsis (fast and heavy) plus medium.
2. **Document-level heuristic**: hand-written threshold rule on document-level profile statistics (the synopsis-style router).
3. **Document-level learned**: same learned model and planner but all pages of a document share one path.
4. **Random pages**: spend the same budget on randomly chosen pages.
5. **Oracle**: upper bound with true gains and costs.
6. **Cascade** (added after multi-seed study): run fast, apply simple rules on profile signals, escalate scans and charts
   to heavy and table-like pages to medium/heavy. Pays fast cost plus escalated cost.

## 8. Results

### 8.1 Uniform baselines (test split)
| Pipeline | Recall | Cost (s) |
|---|---|---|
| Fast everywhere | 0.657 | 0.2 |
| Medium everywhere | 0.723 | 71.6 |
| Heavy everywhere | 0.960 | 183.1 |
| Document-level rule | 0.947 | 175.7 |

Why: by page type, fraction of questions whose evidence survives (fast / medium / heavy): text 100/100/100; text+table 87/90/90;
digital table 80/100/100; CSV 26/100/100; chart 0/0/99; scanned text 0/0/95; scanned table 0/0/64.
Medium fixes digital tables only. Only heavy (OCR) recovers scans and charts, and OCR is what makes heavy expensive
(about 0.14 s/page on text pages, 0.8-1.5 s/page on scans and charts).

### 8.2 Multi-seed result (use these in the paper, not the single-split numbers)
Mean recall over 4 test splits, at equal extra-cost budget:

| Budget | Page-level learned | Doc-level learned | Random pages | Oracle |
|---|---|---|---|---|
| 15 % | 0.745 | 0.727 | 0.714 | 0.767 |
| 30 % | 0.803 | 0.774 | 0.754 | 0.835 |
| 45 % | 0.854 | 0.818 | 0.793 | 0.890 |
| 70 % | 0.928 | 0.887 | 0.862 | 0.953 |

Page-level advantage over document-level (95 % bootstrap CI): +1.7 pts (-0.1 to +3.5, **not significant**) at 15 %;
+2.9 (0.2 to 5.6) at 30 %; +3.6 (0.9 to 6.2) at 45 %; +4.2 (2.6 to 5.7) at 70 %. Over random pages: +3.0 to +6.7, always significant.
Gap to oracle: 2.3 to 3.6 pts, significant.

### 8.3 Cascade baseline (honest negative result)
A simple cascade reaches 0.954 recall at 164 s, versus heavy-everywhere 0.954 at 183 s: about 10 % cheaper, no loss. It has
no low-cost operating point. The learned router's real advantage is the **budget dial**: 0.928 at 126 s and 0.854 at 81 s,
where the cascade cannot operate. **Claim carefully:** learned routing is justified when a cost budget is binding, not when near-full
quality is required.

### 8.4 Retriever ablation (extraction fixed to heavy)
Recall@5 is 0.960 for every sound variant, equal to the extraction ceiling. Only ranking changes. BM25+TF-IDF+graph is best
(MRR 0.959, nDCG 0.953 on test). LSA dense vectors are weak (recall 0.744) and hurt fusion. Conclusion: **extraction, not
retrieval, is the bottleneck** in this setting.

### 8.5 Original hypothesis check
The synopsis expected "accuracy near heavy at cost near cheap". **Only partly confirmed**: about 30 % of pages are scans or charts
that only OCR recovers, and OCR dominates cost, so savings are proportional (for example 0.870 recall at about 46 % of the heavy cost)
and not almost free.

## 9. Limitations (state these in the paper; reviewers will find them)
1. **Synthetic, templated corpus** from a single generator. Results may reflect the generator. Real-document validation is the biggest open item.
2. **Evidence recall, not LLM answer accuracy.** No generator is run; EM/F1/faithfulness (promised in the synopsis) are not measured.
3. **Synopsis metrics TEDS, CER and parse F1 are not computed.** They need ground-truth layouts from a real benchmark.
4. **SQL route adds nothing** beyond chunk retrieval on factoid lookups. Aggregate queries (sum, average, filter) are unevaluated.
5. **Scanned tables** are the weakest case (64 % even with heavy) due to OCR digit errors.
6. **Neural embeddings untested**; the "dense" signal is only LSA, so we cannot claim dense vectors do not help.
7. **No diagram/vision-model path**; charts are handled by OCR only.
8. **Costs are CPU seconds on one machine**, assembled from cached per-page timings.
9. **Router transfers from one calibration set** (one generator, one seed); sensitivity to calibration size is untested.
10. Knowledge of the answer keys drives the evidence check, so recall measures extraction/retrieval, not reasoning.

## 10. How to run

```bash
# Fedora:  sudo dnf install tesseract
pip install -r requirements.txt
python gen_corpus.py data/cal 1 30 6          # outdir seed n_pdf_docs n_csv
python gen_corpus.py data/test 2 45 9
for s in 3 4 5; do python gen_corpus.py data/test$s $s 45 9; done
python run_bench.py      # extract + cache (~5 min first run), then results.csv, per_kind.csv, kind_truth.csv, meta.json
python ablate.py         # retriever ablation  -> ablation.csv
python multiseed.py      # ~15 min             -> multiseed.csv, multiseed_summary.csv, bootstrap_ci.csv
python plot.py           # pareto.png, by_kind.png
python demo.py           # terminal demo for the presentation (trains router.pkl first)
```

## 11. Suggested structure of the research paper

1. **Abstract**: problem, method (page-level learned budgeted routing), headline numbers (8.2), honest conclusion (8.3).
2. **Introduction**: RAG, ingestion bottleneck, heterogeneous corpora, cost; contributions (see below).
3. **Related Work**: use synopsis Table 1 (TableRAG, HM-RAG, HetaRAG, OHRBench, semantic chunking) and bibliography; position the gap.
4. **Problem formulation**: Section 2 formal statement; note the multiple-choice-knapsack structure.
5. **Method**: profiler, three paths, hybrid index, learned router + greedy planner (Section 4).
6. **Experimental setup**: synthetic corpus design, splits, baselines, metrics (Sections 5-7).
7. **Results**: 8.1 uniform table + per-kind figure, 8.2 Pareto figure + CIs, 8.3 cascade, 8.4 retriever ablation.
8. **Discussion**: when routing is worthwhile; why extraction is the bottleneck; which signals mattered (feature importances in `meta.json`).
9. **Limitations and future work**: Section 9.
10. **Conclusion**, **References**.

**Contributions you can defend:**
1. A page-granular, learned, budget-constrained routing formulation for heterogeneous ingestion.
2. A measured cost/accuracy frontier with confidence intervals, including significant gains over document-level and random routing.
3. A negative/nuanced finding: a simple cascade matches the learned router near full quality, so the learned budget dial is the benefit.
4. Evidence that extraction rather than retrieval limits quality on mixed corpora (ablation).
5. An open, reproducible pipeline and a synthetic benchmark generator with exact page-level ground truth.

Do NOT claim: generalisation to real documents, improved LLM answer accuracy, or that dense or SQL indexing helps. We have not shown these.

## 12. Suggested presentation outline (12-15 slides)

1. Title, team, guide.
2. What is RAG (3-step diagram: ingest, retrieve, generate).
3. Why ingestion matters ("garbage in, garbage out"); one example of a flattened table.
4. Problem: mixed documents, information loss versus cost (use the 0/0/99 % table for scans and charts).
5. Research gap and objectives (synopsis Section 2.2, 2.5).
6. Our idea: profiler -> router -> three paths -> hybrid index (architecture diagram, Section 4).
7. The three paths (table from 4.2) with a visual of one scanned page and one table.
8. How the router learns and the budget dial (calibration run, random forest, greedy knapsack).
9. Experimental setup: synthetic corpus, splits, baselines, metric.
10. Results 1: uniform baselines and per-kind chart (`by_kind.png`).
11. Results 2: Pareto curve (`pareto.png`) and multi-seed table with CIs.
12. Honest finding: cascade baseline and hypothesis only partly confirmed.
13. Retriever ablation: extraction is the bottleneck.
14. Live demo (`demo.py`): page-by-page routing, fast-only answer versus routed answer.
15. Limitations and future work (real data, LLM generation, TEDS/CER, aggregate SQL, neural embeddings); conclusion.

Likely examiner questions: Why synthetic data? Why not just use heavy everywhere? Why page-level instead of document-level? How is the budget chosen?
What if the router is wrong? Does it help the LLM answer? Prepare answers from Sections 3, 8 and 9.

## 13. Work still open (candidates for the remaining effort)
- Real-document validation on public PDFs with tables and scans (largest credibility gain).
- LLM answer generation with a fixed generator (EM/F1, faithfulness), as promised in the synopsis.
- TEDS, CER and parse F1 on a table/OCR benchmark.
- Aggregate SQL queries to test whether the SQL route earns its place.
- Neural embedder run (`RAG_EMBEDDER=minilm ablate.py`).
- Router sensitivity to calibration-set size and to a different generator.
- Update the "Remaining work" list in `REPORT_CH5_CH6.md` (multi-seed CIs are already done).

## 14. File map
| File | Purpose |
|---|---|
| `gen_corpus.py` | Synthetic corpus + ground-truth questions |
| `pipeline.py` | Profiler, 3 extraction paths, hybrid index, SQL store, evidence check |
| `router.py` | Learned gain/cost predictor, greedy budget planner, random planner |
| `run_bench.py` | Calibrate on `cal`, evaluate on `test`; writes `results.csv`, `per_kind.csv`, `kind_truth.csv`, `meta.json` |
| `ablate.py` | Retriever ablation -> `ablation.csv` |
| `multiseed.py` | Four-split evaluation, bootstrap CIs, cascade baseline |
| `plot.py` | `pareto.png`, `by_kind.png` |
| `demo.py` | Terminal demo for the presentation |
| `REPORT_CH5_CH6.md` | Draft Chapters 5 (implementation) and 6 (results) |
| `Synopsis_RAG_Ingestion-pdf.pdf` | Original proposal (outside the repo) |
