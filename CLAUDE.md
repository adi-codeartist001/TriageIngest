# TriageIngest: project notes for Claude Code

GLA University B.Tech research project, "Efficient Heterogeneous Data Ingestion for RAG". A small learned router decides, page by
page, which of three extraction paths to use (fast text / medium tables / heavy OCR + row-bound tables + SQL) under a time budget;
the pages go into one index (BM25 + TF-IDF + entity graph, RRF) and a Groq LLM answers. README.md has the commands, RESULTS.md the
synthetic results, `TriageIngest_Explained_From_Zero.md` a plain-language explanation. Read those first.

## Setup and checks
```bash
source .venv/bin/activate && export PYTHONPATH=src:scripts
pytest tests -q            # expect: 25 passed, 1 xfailed (the xfail is a known limitation, leave it)
```
Needs Tesseract on PATH and `GROQ_API_KEY` (optionally `GROQ_API_KEY_2...`) in `.env` (git-ignored; never print or commit it).
Groq free tier: 200K tokens/day per account and model, so cache LLM calls (src/generate.py already does).

## Rules for changes
- **Dev vs held-out.** Dev split = `data/real_cal` + `data/real_test` (already inspected, fine to tune on). Held-out splits `real2`, `real3`
  must NOT be used for tuning or inspected; only run the final before/after on them.
- **Every improvement goes behind a switch, OFF by default** (`TRIAGE_OPTS="name"` / `P.OPTS` in src/pipeline.py), so old caches and
  results stay valid. Build the variant cache with `scripts/refresh_cache.py <splits> --variant NAME --opts NAME --scope digital|scan|all`,
  evaluate with `python scripts/real_eval.py --variant NAME`, then
  `python scripts/compare_runs.py results/real/real results/real/real_NAME` (paired bootstrap over documents, 95% CI).
  Report recall AND time AND regret; call a change "significant" only if the interval excludes 0.
- **Synthetic results must not change** unless intended: check a change against `data/test/cache.pkl` (re-extract table/mixed/csv pages and
  compare chunks, as in the earlier check: 256 page extractions, 0 differences) and keep `pytest` green.
- Add a test for every new behaviour; prove it fails on the old code when possible.
- Do not delete or rewrite the user's baseline files (`results/real/real`, `results/real/real_v1`, `data/*/cache.pkl`). Variant caches are separate files.
- Do not commit `data/real*/`, `.env`, model caches. Commit code, tests, docs and small result CSVs.

## State on 2026-12-05
Done: LLM answer generation (src/generate.py), formats (txt/md/tsv/xlsx/docx/images), CER/TEDS (scripts/extraction_quality.py), MiniLM vs LSA,
cost report, real-data loader/evaluator (scripts/real_data.py, real_eval.py, OHR-Bench), table-row fix (blank first cell) + looser answer matcher.
Dev baseline (results/real/real, 139 questions, 30 test docs): fast .626, medium .590, heavy .698 (263 s vs 0.5 s), page router @30% .683 (88 s),
oracle @30% .741, random pages @30% .659, document-level router @30% .691. Learned router is NOT significantly better than simple baselines yet.

## Improvement plan (do in this order; measure each on dev, final on held-out)
0. Held-out data (user runs on laptop): `python scripts/real_data.py ohr --docs 60 --seed 1 --tag real2 --exclude real`, then `--seed 2 --tag real3 --exclude real,real2`,
   then `python scripts/real_eval.py --tag real2` and `--tag real3` (this is the "before").
1. **Guard** (code is in pipeline.py behind `guard`, threshold 0.9 chosen on the calibration split): a rebuilt table must keep >= 90% of the words in its box,
   else keep plain text. `data/real_test/cache_guard.pkl` exists; build `real_cal` too, evaluate, compare. Unfinished.
2. **Router labels**: label calibration gain by text overlap with the true page text (`data/real_*/truth.json`) instead of question hits, so pages without
   questions teach the router (only 13 of 56 scanned test pages had a question; heavy-gain AUC is 0.64). Compare AUC, regret, recall at budgets.
3. **Retrieval**: link table captions above/below, prefix chunks with the page heading, retest MiniLM on real questions (about 20 of 49 heavy misses were retrieval).
4. **OCR on real scans** (parse F1 only ~0.55): 300 dpi, deskew/clean, psm choices. Scope `scan`.
5. **LLM text-to-SQL** over extracted tables (the SQL store answered 3 of 139 real questions).
6. Vision model for charts, only if time allows.
7. Final: apply accepted changes, run real2 and real3 before/after with CIs, update RESULTS.md and `results/real/` summaries.

## Known facts worth remembering
- Real data is much harder than synthetic (heavy ~70% vs 94%). Heavy only helps on pages without a text layer (all routing gain is on scans) and can hurt digital tables.
- The router at 30% budget sent 50 of the 56 scanned test pages to heavy. It matches heavy within ~1.5 points at about a third of the time.
- Answer checker for real data is `real_data.ev_real` (right page + answer text, looser for multi-word answers); selection uses `norm_select` so the 60 documents per seed stay fixed.
