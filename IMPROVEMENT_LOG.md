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
