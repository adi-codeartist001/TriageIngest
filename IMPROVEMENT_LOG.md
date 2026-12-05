# Improvement log (branch `improvements`)

Rules: every change is a switch, OFF by default. Tuning only on the dev split (`real_cal` + `real_test`, 139 test questions, 30 documents).
Held-out `real2` / `real3` are used only in step 7. Numbers: paired bootstrap over documents, 95% CI (`scripts/compare_runs.py`).
**Accept rule (fixed 2026-12-05 before steps 3-5):** accept only if the dev CI excludes 0 for recall (step 3: for retrieval hit rate) AND there is
no significant loss in recall or time AND synthetic results are unchanged AND pytest is green. Otherwise it stays an off-by-default switch and is
reported as an ablation.

Synthetic check = `scripts/synth_check.py` (re-extract the 128 table/mixed/csv pages of `data/test` on medium + heavy, compare with `cache.pkl`).

## Step 0: held-out data
`real2` (60 docs, 535 pages, 259 questions) and `real3` (60 docs, 641 pages, 247 questions) built with `real_data.py ohr --seed 1/2`
(`--exclude` the earlier tags). Baselines (`results/real/real2`, `results/real/real3`) run with the default path. Contents not inspected.

## Step 1: guard (`TRIAGE_OPTS=guard`, `refresh_cache.py --variant guard --opts guard --scope digital`)
A rebuilt table must keep >= 90% of the words in its box, otherwise the words stay plain text.
Dev: 79 pages re-extracted, chunks changed on only 21 pages (cal 4 medium + 8 heavy, test 0 + 9); no question gained or lost.

| setup | recall A | recall B | change | 95% CI | sig | time A -> B | regret A -> B |
|---|---|---|---|---|---|---|---|
| fast everywhere | .626 | .626 | 0 | [0, 0] | no | 0.5 -> 0.5 | |
| medium everywhere | .590 | .590 | 0 | [0, 0] | no | | |
| heavy everywhere | .698 | .698 | 0 | [0, 0] | no | 257.7 -> 260.0 | |
| routed @0.15 | .612 | .612 | 0 | [0, 0] | no | 48.5 -> 49.6 | .129 -> .129 |
| routed @0.30 | .683 | .683 | 0 | [0, 0] | no | 86.0 -> 85.9 | .058 -> .058 |
| routed @0.50 | .683 | .683 | 0 | [0, 0] | no | 92.5 -> 92.4 | .058 -> .058 |

Synthetic: 256 extractions, 0 differences with and without the switch. pytest: green (2 new tests).
**Verdict: INCONCLUSIVE (no effect on dev).** Harmless, but dev has too few affected pages to show a benefit. Not accepted by the rule
(CI does not exclude 0); kept as a switch and reported as an ablation in step 7.

## Step 2: text-overlap router labels (`real_eval.py --labels text`)
The router learns calibration gain from word-F1 against the true page text (x average questions per page) instead of question hits, so pages
without questions teach it. Results in `results/real/real_textlabels` (the `real_q` router in the same run is the question-label control).

| setup | recall A | recall B | change | 95% CI | sig | time A -> B | regret A -> B |
|---|---|---|---|---|---|---|---|
| routed @0.05 | .612 | .669 | +.058 | [0.000, .136] | no | | |
| routed @0.15 | .612 | .676 | +.065 | [0.000, .149] | no | 48.5 -> 41.1 | .129 -> .065 |
| routed @0.30 | .683 | .691 | +.007 | [-.021, .042] | no | 86.0 -> 81.9 | .058 -> .050 |
| routed @0.50 | .683 | .691 | +.007 | [-.021, .042] | no | 92.5 -> 81.9 | .058 -> .050 |

Router diagnostics (test pages): heavy-gain AUC .688 (text labels) vs .691 (question labels); Spearman of predicted gain vs true text gain
.424 vs .498. The low-budget gain is 9 questions on 3 documents. Synthetic: not affected (training-time switch only). pytest: green (1 new test).
**Verdict: INCONCLUSIVE.** CI lower bound is exactly 0 and the diagnostics did not improve. Ablation only.

## Step 3: retrieval (`headprefix`, `doctitle`, `caption`; `scripts/retrieval_eval.py`)
- `headprefix`: first 8 words of the page's running text are written in front of the page's other chunks (index time, `P.prep_chunks`).
- `doctitle`: first 8 words of the document's first page are written in front of every chunk of the document (index time).
- `caption`: a "Table N / Figure N" line directly BELOW a detected table is added to the table context (extraction time, digital scope,
  `refresh_cache.py --variant caption --opts caption --scope digital`; 79 dev pages re-extracted).
- MiniLM retest: **NOT RUN.** `sentence_transformers` is not installed in `.venv` (it needs torch and a model download). Needs your decision.

Retrieval with heavy extraction fixed, dev (273 questions, cal + test, top-k chunks of the right page containing the answer; 95% paired bootstrap over documents):

| variant | hit@1 | hit@3 | hit@5 | hit@10 | MRR@10 | hit@5 change [CI] | hit@10 change [CI] |
|---|---|---|---|---|---|---|---|
| base | .421 | .637 | .714 | .747 | .538 | | |
| headprefix | .432 | .652 | .725 | .762 | .550 | +.011 [-.004, .026] no | +.015 [-.004, .034] no |
| doctitle | .421 | .648 | .714 | .751 | .540 | 0 [-.011, .011] no | +.004 [-.007, .017] no |
| headprefix + doctitle | .436 | .648 | .722 | .766 | .550 | +.007 [-.010, .025] no | **+.018 [+.004, .033] YES** |
| caption | .421 | .641 | .714 | .751 | .539 | 0 [0, 0] no | +.004 [0, .011] no |

16 comparisons were made (4 variants x 4 metrics); only one has a CI excluding 0 (hit@10, combined variant, lower bound .004), which is
what chance alone could produce. hit@5 (the k the answer step reads) is not significant for any variant.

End-to-end dev recall (`real_eval.py --opts ...`, 139 test questions): headprefix+doctitle: heavy .698 -> .705, routed@0.3 .683 -> .683 (CI [-.027, .031]),
routed@0.15 .612 -> .626 (CI [-.022, .059]), regret@0.15 .129 -> .115, time unchanged (index-time change). headprefix alone: heavy .705, routed@0.3 .683 -> .683,
all CIs contain 0. Nothing significant.

Synthetic: extraction check = 256 extractions, 0 differences for caption and for headprefix+doctitle. BUT an end-to-end synthetic check of the
index-time switches **changes the synthetic result**: fast-everywhere recall .6574 -> .6796 (MRR .650 -> .673); heavy-everywhere recall unchanged (.9379), MRR .9344 -> .9311.
pytest: 30 passed, 1 xfailed (3 new tests). Default path (switches off) unchanged.
**Verdict: INCONCLUSIVE** for all four (end-to-end recall CIs contain 0; the single significant hit@10 cell is one of 16 and not at k=5).
By the accept rule headprefix+doctitle only passes if hit@10 counts as the primary metric, and it changes synthetic results, so it is NOT accepted.
Stopped here for your review (stop conditions: a significant cell, and a synthetic change).

### Decision on step 3 (user, 2026-12-05)
`headprefix`, `doctitle` and `caption` stay OFF by default and are NOT accepted (accept rule unchanged). `headprefix`+`doctitle` is declared as a
single held-out ablation for step 7, with primary metrics hit@5 and end-to-end recall (hit@10 secondary). `caption` is a separate declared ablation.
MiniLM: install as an optional dependency (`requirements-optional.txt`), dev-only retest, switch OFF by default (`RAG_EMBEDDER=minilm` + `dense` in `--use`).

## Step 4: OCR on real scans (`ocr300`, `deskew`, `ocrpsm3`; scope `scan`; `scripts/ocr_eval.py`)
- `ocr300`: scan at 300 dpi (line-removal length scaled). `deskew`: projection-profile rotation within +-3 deg. `ocrpsm3`: Tesseract `--psm 3` (automatic
  segmentation) instead of `--psm 6` for the full-page read. Variant caches built with `refresh_cache.py real_cal real_test --variant NAME --opts NAME --scope scan`
  (56 test scan pages + cal scans; 68 scan pages with ground truth text).
- Parse F1 of the heavy reading vs the true page text (word-set F1, paired bootstrap over documents). Timings of the first three were measured with four jobs running
  at once and are inflated; only `ocrpsm3` was rebuilt alone (heavy seconds 108.7 -> 133.8, +23%).

| variant | parse F1 base | parse F1 variant | change [95% CI] | significant |
|---|---|---|---|---|
| ocr300 | .533 | .531 | -.001 [-.024, .026] | no |
| deskew | .533 | .535 | +.003 [-.005, .016] | no |
| ocr300 + deskew | .533 | .526 | -.006 [-.026, .018] | no |
| ocrpsm3 | .533 | .624 | **+.091 [+.028, +.126]** | **YES** |

End-to-end dev recall for `ocrpsm3` (139 test questions): heavy-everywhere .698 -> .691 (CI [-.079, .049]), routed@0.15 .612 -> .626 ([0, .049]),
routed@0.3 .683 -> .669 ([-.069, .036]), routed@0.5 .683 -> .683 ([-.043, .045]); regret@0.15 .129 -> .115, @0.3 .058 -> .072. Time: heavy-everywhere 257.7 -> 276.9 s (+7%),
routed@0.5 92.5 -> 111.1 s (+20%). Nothing significant for question recall.
Synthetic (74 synthetic scan pages, heavy path, answers found on the right page): 139 of 167 -> **135 of 167** with `ocrpsm3` (extraction time 118.7 -> 119.5 s). So the synthetic result
changes (-4 answers). `ocr300` / `deskew` were not synthetic-checked (not significant on dev). pytest: 32 passed, 1 xfailed (2 new tests).
**Verdict: INCONCLUSIVE (not accepted).** `ocrpsm3` reads real scans clearly better (parse F1 +9 points, CI excludes 0) but this does not show up as question recall
(CI contains 0), it slightly lowers synthetic scan answers, and it costs about +20% OCR time. By the accept rule (recall CI must exclude 0) it stays an ablation.
`ocr300` and `deskew`: REJECT (no effect, 300 dpi costs about 2.8x OCR time in the loaded measurement).
Stopped for review (stop conditions: a significant dev result, and a synthetic change).

### Embeddings / reranker (fastembed) - PENDING
`requirements-optional.txt` now lists only `fastembed` (lazy import). Earlier in this session I installed `torch` and `sentence-transformers` into `.venv` (via uv) and into the system
Python (via /usr/bin/pip) before the instruction changed; they are NOT used and NOT in any requirements file.

### Step 4 follow-up: does the answer text appear in the OCR, psm 6 vs psm 3? (no new OCR; dev cal + test)
Questions that sit on scanned pages (no text layer): only **26** in the whole dev split (139 test questions + the calibration questions; 56 test scan pages hold few questions).
Answer text present in the page's heavy reading: psm 6 **18 of 26** (69%), psm 3 **20 of 26** (77%); both 18, only-psm-3 2, only-psm-6 0, neither 6.
So psm 3 never loses an answer on a scan page and gains 2, but 26 questions cannot show a recall change (parse F1 is measured on 68 pages, 26 questions on scans).
The end-to-end heavy-everywhere change (3 gained, 4 lost) comes from the retrieval ranking competing across the whole index (different chunk text on every scan page), not from the OCR losing answers.
**Declared held-out ablation (user, 2026-12-05): `ocrpsm3`, main metrics parse F1 and end-to-end recall.**
Policy change (user): log and continue when a switch is significant on a secondary metric but fails the accept rule; stop only for an ACCEPT, a default-path change,
a significant loss on the primary metric, broken tests, or a needed decision.

### Cleanup (user request)
Removed from `.venv`: torch, sentence-transformers, transformers, sympy, mpmath, jinja2, markupsafe, safetensors, kernels. Removed from the system Python (~/.local):
torch, sentence-transformers, transformers, sympy, mpmath, networkx, safetensors, kernels. Left in place (shared or pre-existing, not clearly torch-only): huggingface_hub, pyarrow,
tokenizers, numpy/scipy/scikit-learn, jinja2/markupsafe (system), setuptools. `fastembed` (+ onnxruntime, ~73 MB, fastembed itself <1 MB) installed in `.venv` only.

### Declared held-out ablations (fixed BEFORE step 7; decided on dev only)
guard; text labels (`--labels text`); `headprefix`+`doctitle` (primary: hit@5 and end-to-end recall, hit@10 secondary); `caption` (separate); `ocrpsm3` (main: parse F1 and end-to-end recall);
`fe-minilm` dense (chosen over bge-small and e5-small by the user's tie-break rule: hit@5 CIs overlap, so smaller/faster model); `llmsql` (step 5). Nothing passed the accept rule on dev, so the
"accepted bundle" is empty: held-out before/after = default path vs each ablation. Step 6 (vision model) is skipped: needs a new model/API dependency (your decision).

### Embeddings via fastembed (ONNX, dev only; `RAG_EMBEDDER=fe-minilm|fe-bge|fe-e5`, off by default; `requirements-optional.txt`)
Dense list added to the fused ranking (BM25 + TF-IDF + graph + dense), heavy extraction fixed, 273 dev questions, paired bootstrap over documents:

| model | hit@5 [change vs base, CI] | hit@10 [change, CI] | MRR@10 | embed 600 chunks (alone) | model files |
|---|---|---|---|---|---|
| base (no dense) | .714 | .747 | .538 | | |
| all-MiniLM-L6-v2 | .722 [+.007, -.023..+.040] | .766 [+.018, -.008..+.047] | .550 | 13.3 s | ~182 MB (ONNX) |
| bge-small-en-v1.5 (quantised) | .707 [-.007, -.037..+.025] | .773 [+.026, 0..+.055] | .549 | 99.7 s | ~134 MB |
| multilingual-e5-small (custom, query:/passage:) | .736 [+.022, -.007..+.054] | .773 [+.026, -.004..+.059] | .557 | 87.6 s | ~0.5 GB |

No significant difference at k=5 or k=10; hit@5 CIs overlap, so the smaller/faster model (MiniLM, 7x faster than the other two) is the pick. The 30-minute budget was exceeded on wall-clock
because bge/e5 embedding is slow on CPU (about 8 min per model for all dev chunks, partly under load). Install: fastembed itself <1 MB + onnxruntime ~73 MB in `.venv` only; torch/sentence-transformers removed.
Chinese pages: not analysed separately (no per-language split was built); e5 was not better than MiniLM overall (.736 vs .722 hit@5, CIs overlap).
End-to-end dev recall with MiniLM dense (139 test questions): fast .626 -> .662 (CI -.008..+.082), medium .590 -> .612, heavy .698 -> .705 (-.040..+.053), routed@0.05 .612 -> .662 (0.000..+.107),
routed@0.15 .612 -> .655 (-.014..+.104), routed@0.3 .683 -> .712 (-.035..+.093), regret@0.3 .058 -> .072. Nothing significant. Embedding time is NOT in the "sec" column: embedding
all dev chunks took about 8 minutes (CPU), versus 257.7 s for heavy extraction, so the true time cost is large. Synthetic: earlier dense results (RESULTS.md section 4) showed dense hurting MRR, so the
synthetic check is the existing `embedding_comparison` table (dense off by default, unchanged). **Verdict: INCONCLUSIVE (ablation).** Reranker (optional): not run (time).

## Step 5: LLM text-to-SQL (`TRIAGE_OPTS=llmsql`, `real_eval.py --opts llmsql`; `generate.make_sql_hook`)
When the rule-based SQL lookup finds nothing, an LLM (Groq, `qwen/qwen3.8-27b`, temp 0, max 150 tokens) writes one SELECT over the 3 tables most relevant to the question
(pre-filter by word overlap with table context, column names and row labels; prompt = table names, columns, 4 sample rows). Only a single read-only SELECT is run (`PRAGMA query_only`, DML/DDL/multi-statement rejected).
Cached in `results/llm/sql_cache.jsonl`; fails fast: a daily quota switches the hook off, per-minute limits wait and retry (3 failures -> off); token cap 400K per run.
Run notes: the first run switched itself off after one per-minute rate limit (my hook was too strict; fixed to retry); the second run used the cache (1,589 cached calls in total),
key #1 hit its daily quota (7 keys left) and the **400K-token cap was reached before the end of the run**, so the late setups (some routed/random ones) ran without LLM SQL.
`heavy_everywhere` (the setup that contains the most tables, run early) is complete.

| setup | recall A | recall B | change [95% CI] | significant |
|---|---|---|---|---|
| heavy everywhere | .698 | .698 | 0 [0, 0] | no |
| routed @0.15 / 0.3 / 0.5 | .612 / .683 / .683 | same | 0 [0, 0] | no |

SQL-answered questions (`sql_hit`): 0.000 (rule-based) -> 0.014 = 2 of 139 under heavy everywhere (both already found through chunks), so recall does not move; time cost is LLM latency/tokens only (not in the "sec" column).
Synthetic: not run (the switch is only reachable when a hook is installed; default path unchanged: pytest 36 passed, 1 xfailed, 3 new tests, no network). I did not inspect why only 2 questions were answered by SQL (not verified); a likely reason is that extracted tables rarely line up with the question wording, which would make table extraction, not the SQL step, the bottleneck. **Verdict: REJECT / no effect (ablation `llmsql` still declared for held-out).**

## Step 7: held-out before/after (real2 + real3, 60 documents, 506 questions; stopped early at the user's request)
Before = default path (`results/real/real2`, `results/real/real3`); after = each declared ablation (`results/real/real{2,3}_<ablation>`). The real3 baseline was re-run with the default path: all 106 found-flags and every
recall identical (`real3_rerun`). Full table with per-split and pooled CIs, time and regret: `results/real/heldout_ablations.csv` / `.md` (`scripts/heldout_report.py`). No accepted changes (nothing passed the dev rule),
so every row is a declared ablation. **Not run (stopped by the user): `llmsql` and `fe-minilm` on held-out** (an incomplete real2_llmsql run was deleted); step 6 skipped.

Pooled over both splits (paired bootstrap over documents, 95% CI):

| ablation | setup | recall before -> after | CI | sig | time before -> after |
|---|---|---|---|---|---|
| guard | all | identical | [0, 0] | no | +0.5% |
| text labels | routed@0.3 | .686 -> .712 | [-.005, +.067] | no | 195 -> 186 s |
| text labels | routed@0.5 | .704 -> .730 | [-.005, +.067] | no | 279 -> 238 s |
| headprefix+doctitle | heavy everywhere | .690 -> .712 | [+.004, +.048] | **YES** | unchanged |
| headprefix+doctitle | routed@0.3 | .686 -> .704 | [+.004, +.037] | **YES** | unchanged |
| headprefix+doctitle | routed@0.5 | .704 -> .726 | [+.005, +.042] | **YES** | unchanged |
| caption | all | identical | [0, 0] | no | +0.7% |
| ocrpsm3 | routed@0.3 | .686 -> .704 | [0.000, +.041] | no | 195 -> 218 s (+12%) |
| ocrpsm3 | heavy everywhere | .690 -> .690 | [-.022, +.022] | no | +0.7% |

Per split, `headprefix+doctitle` is positive in all four split x setup cells shown (real2 heavy +.025, routed@0.3 +.017; real3 +.019, +.019) but each split alone has a CI whose lower bound is 0.000 (not significant).
Retrieval hit@5 (declared primary): real2 .726 -> .741 (CI -.004..+.040), real3 .692 -> .713 (0.000..+.049); hit@10: +.015 (real2), -.012 (real3, CI -.038..+.009): not significant.
`ocrpsm3` parse F1 on scan pages: real2 .692 -> .742 (CI -.012..+.087, n.s., 76 pages), real3 .633 -> .707 (+.074, CI +.005..+.147, **significant**, 82 pages); dev was .533 -> .624 (significant).
Text labels per split: real2 routed@0.3 +.033 (CI -.009..+.101), real3 +.019 (-.021..+.068); regret .050 -> .017 and .085 -> .066.
Caution: 7 ablations x 5 setups were examined; the three significant cells are all for the one declared `headprefix+doctitle` ablation and are correlated (same change, overlapping setups), not independent findings.
Synthetic cost of `headprefix+doctitle`: fast-everywhere synthetic recall changes .657 -> .680 and heavy MRR .934 -> .931 (see step 3).
