# Real-document run: real

Calibration: 276 pages, 134 questions. Test: 275 pages, 139 questions. 56 test pages have no text layer.

## Setups (all numbers on the test documents)

| setup | router | budget | recall | regret_vs_oracle | chunk_recall | sql_hit | mrr10 | sec | sec_per_1k_pages | pct_fast | pct_medium | pct_heavy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fast_everywhere | - |  | 0.597 |  | 0.597 | 0.000 | 0.488 | 0.529 | 1.925 | 100.000 | 0.000 | 0.000 |
| medium_everywhere | - |  | 0.532 |  | 0.532 | 0.000 | 0.429 | 23.084 | 83.941 | 0.000 | 100.000 | 0.000 |
| heavy_everywhere | - |  | 0.647 |  | 0.647 | 0.000 | 0.493 | 256.588 | 933.047 | 0.000 | 0.000 | 100.000 |
| doc_rule | - |  | 0.669 |  | 0.669 | 0.000 | 0.515 | 245.375 | 892.274 | 32.727 | 4.364 | 62.909 |
| page_routed | real | 0.050 | 0.597 | 0.094 | 0.597 | 0.000 | 0.488 | 17.263 | 62.774 | 94.909 | 0.000 | 5.091 |
| oracle | real | 0.050 | 0.691 |  | 0.691 | 0.000 | 0.569 | 14.694 | 53.432 | 96.000 | 0.000 | 4.000 |
| doc_routed | real | 0.050 | 0.626 | 0.065 | 0.626 | 0.000 | 0.509 | 15.497 | 56.352 | 86.182 | 0.000 | 13.818 |
| page_routed | real | 0.150 | 0.590 | 0.129 | 0.590 | 0.000 | 0.492 | 49.031 | 178.295 | 88.727 | 0.000 | 11.273 |
| oracle | real | 0.150 | 0.719 |  | 0.719 | 0.000 | 0.581 | 19.731 | 71.750 | 94.909 | 0.000 | 5.091 |
| doc_routed | real | 0.150 | 0.590 | 0.129 | 0.590 | 0.000 | 0.487 | 48.486 | 176.312 | 82.545 | 0.000 | 17.455 |
| page_routed | real | 0.300 | 0.655 | 0.065 | 0.655 | 0.000 | 0.543 | 85.899 | 312.359 | 79.636 | 0.000 | 20.364 |
| oracle | real | 0.300 | 0.719 |  | 0.719 | 0.000 | 0.581 | 19.731 | 71.750 | 94.909 | 0.000 | 5.091 |
| doc_routed | real | 0.300 | 0.655 | 0.065 | 0.655 | 0.000 | 0.534 | 85.726 | 311.731 | 70.909 | 0.000 | 29.091 |
| page_routed | real | 0.500 | 0.669 | 0.050 | 0.669 | 0.000 | 0.533 | 99.503 | 361.827 | 77.455 | 0.000 | 22.545 |
| oracle | real | 0.500 | 0.719 |  | 0.719 | 0.000 | 0.581 | 19.731 | 71.750 | 94.909 | 0.000 | 5.091 |
| doc_routed | real | 0.500 | 0.669 | 0.050 | 0.669 | 0.000 | 0.526 | 143.677 | 522.462 | 45.455 | 0.000 | 54.545 |
| page_routed | real | 0.700 | 0.669 | 0.050 | 0.669 | 0.000 | 0.533 | 99.503 | 361.827 | 77.455 | 0.000 | 22.545 |
| oracle | real | 0.700 | 0.719 |  | 0.719 | 0.000 | 0.581 | 19.731 | 71.750 | 94.909 | 0.000 | 5.091 |
| doc_routed | real | 0.700 | 0.676 | 0.043 | 0.676 | 0.000 | 0.515 | 195.465 | 710.783 | 31.636 | 0.000 | 68.364 |
| page_routed | synthetic | 0.050 | 0.561 | 0.144 | 0.561 | 0.000 | 0.463 | 19.796 | 71.984 | 58.909 | 41.091 | 0.000 |
| oracle | synthetic | 0.050 | 0.705 |  | 0.705 | 0.000 | 0.572 | 16.342 | 59.424 | 95.636 | 0.000 | 4.364 |
| doc_routed | synthetic | 0.050 | 0.583 | 0.122 | 0.583 | 0.000 | 0.485 | 32.346 | 117.621 | 69.091 | 29.818 | 1.091 |
| page_routed | synthetic | 0.150 | 0.583 | 0.137 | 0.583 | 0.000 | 0.482 | 67.099 | 243.995 | 40.364 | 46.182 | 13.455 |
| oracle | synthetic | 0.150 | 0.719 |  | 0.719 | 0.000 | 0.581 | 19.731 | 71.750 | 94.909 | 0.000 | 5.091 |
| doc_routed | synthetic | 0.150 | 0.561 | 0.158 | 0.561 | 0.000 | 0.457 | 38.760 | 140.946 | 40.364 | 58.545 | 1.091 |
| page_routed | synthetic | 0.300 | 0.640 | 0.079 | 0.640 | 0.000 | 0.529 | 116.273 | 422.813 | 30.545 | 44.364 | 25.091 |
| oracle | synthetic | 0.300 | 0.719 |  | 0.719 | 0.000 | 0.581 | 19.731 | 71.750 | 94.909 | 0.000 | 5.091 |
| doc_routed | synthetic | 0.300 | 0.561 | 0.158 | 0.561 | 0.000 | 0.465 | 85.785 | 311.946 | 24.364 | 60.000 | 15.636 |
| page_routed | synthetic | 0.500 | 0.647 | 0.072 | 0.647 | 0.000 | 0.519 | 150.794 | 548.341 | 22.182 | 30.545 | 47.273 |
| oracle | synthetic | 0.500 | 0.719 |  | 0.719 | 0.000 | 0.581 | 19.731 | 71.750 | 94.909 | 0.000 | 5.091 |
| doc_routed | synthetic | 0.500 | 0.647 | 0.072 | 0.647 | 0.000 | 0.516 | 136.320 | 495.707 | 18.182 | 43.273 | 38.545 |
| page_routed | synthetic | 0.700 | 0.655 | 0.065 | 0.655 | 0.000 | 0.534 | 190.079 | 691.195 | 14.182 | 31.273 | 54.545 |
| oracle | synthetic | 0.700 | 0.719 |  | 0.719 | 0.000 | 0.581 | 19.731 | 71.750 | 94.909 | 0.000 | 5.091 |
| doc_routed | synthetic | 0.700 | 0.662 | 0.058 | 0.662 | 0.000 | 0.511 | 173.561 | 631.131 | 10.545 | 36.727 | 52.727 |
| random_pages | - | 0.150 | 0.614 |  | 0.614 | 0.000 | 0.499 | 46.527 | 169.189 | 62.909 | 17.455 | 19.636 |
| random_pages | - | 0.300 | 0.616 |  | 0.616 | 0.000 | 0.508 | 91.963 | 334.411 | 49.212 | 13.818 | 36.970 |
| random_pages | - | 0.500 | 0.643 |  | 0.643 | 0.000 | 0.515 | 151.067 | 549.334 | 31.758 | 10.061 | 58.182 |

## Router quality on real pages

| router | auc_gain_medium | spearman_cost_medium | auc_gain_heavy | spearman_cost_heavy |
|---|---|---|---|---|
| real |  | 0.927 | 0.642 | 0.911 |
| synthetic |  | -0.543 | 0.613 | 0.177 |

## What each path can find

| path | questions_answered | of | total_seconds |
|---|---|---|---|
| fast | 100 | 139 | 0.500 |
| medium | 92 | 139 | 23.100 |
| heavy | 110 | 139 | 256.600 |

## Worked example 1: pages where heavy reading saved answers (fast missed them)

- **administration_DUDE_182228e839cfb822d19f389d502187be.pdf#1** (page 2, table): fast found 0, heavy found 4 of 4; heavy cost 1.40s vs fast 0.0001s; real router predicted gain 0.28. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_182228e839cfb822d19f389d502187be.pdf#2"`
- **law_DUDE_39dff27605b4806c75e7ae30609a05d0.pdf#6** (page 7, text): fast found 0, heavy found 2 of 2; heavy cost 2.03s vs fast 0.0024s; real router predicted gain 0.0. Inspect: `python scripts/real_eval.py --inspect "law_DUDE_39dff27605b4806c75e7ae30609a05d0.pdf#7"`
- **textbook_DUDE_283e545ac2e75e9f03ceb3fde4b837db.pdf#3** (page 4, text): fast found 0, heavy found 1 of 1; heavy cost 1.02s vs fast 0.0006s; real router predicted gain 0.0. Inspect: `python scripts/real_eval.py --inspect "textbook_DUDE_283e545ac2e75e9f03ceb3fde4b837db.pdf#4"`
- **manual_DUDE_59e7bde1539f952ab01c87a0aba014d8.pdf#6** (page 7, text): fast found 0, heavy found 1 of 1; heavy cost 1.66s vs fast 0.0002s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_59e7bde1539f952ab01c87a0aba014d8.pdf#7"`
- **administration_DUDE_9e57a5bd3776724cf51dd67ef7c4617f.pdf#0** (page 1, table): fast found 0, heavy found 1 of 1; heavy cost 0.96s vs fast 0.0001s; real router predicted gain 0.28. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_9e57a5bd3776724cf51dd67ef7c4617f.pdf#1"`
- **administration_DUDE_9e57a5bd3776724cf51dd67ef7c4617f.pdf#4** (page 5, text): fast found 0, heavy found 1 of 1; heavy cost 1.39s vs fast 0.0001s; real router predicted gain 0.28. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_9e57a5bd3776724cf51dd67ef7c4617f.pdf#5"`

## Worked example 2: questions that even heavy-everywhere missed

- academic_2402.03216v4.pdf p17 (table): *What is the Recall@100 score for language 'zh' using the Multi-vec model on the MIRACL dataset?*  gold = **97.3**. Top chunk retrieved: "badly compared with other methods. This previous study (Izacard et al., 2022), we report Re- is because there are only very limited co-existed call@100 as the p". Inspect: `python scripts/real_eval.py --inspect "academic_2402.03216v4.pdf#17"`
- academic_2402.03216v4.pdf p18 (table): *Which model configuration achieved the highest average nDCG@10 score in the 'M3-w.o.skd' setting?*  gold = **Multi-vec**. Top chunk retrieved: "65.0 64.7 57.9 63.8 86.8 83.9 52.2 75.5 60.1 55.7 85.4 73.8 44.7 40.0 M3-w.o.long Dense-w.o.long 8192 41.2 35.4 35.2 37.5 64.0 59.3 28.8 53.1 41.7 29.8 63.5 51.". Inspect: `python scripts/real_eval.py --inspect "academic_2402.03216v4.pdf#18"`
- academic_2402.03216v4.pdf p17 (table): *Which model achieved the highest average Recall@20 score on the MKQA dataset for cross-lingual retrieval?*  gold = **Dense**. Top chunk retrieved: "97.4 99.1 99.0 96.8 91.0 100.0 All 96.4 98.0 98.9 92.1 92.9 95.6 98.4 95.6 95.2 92.5 98.0 96.0 96.7 97.2 99.4 99.2 97.6 92.3 99.2 Table 12: Recall@100 on the de". Inspect: `python scripts/real_eval.py --inspect "academic_2402.03216v4.pdf#17"`
- academic_2402.03216v4.pdf p17 (table): *Among the Baselines models, which one achieved the highest Recall@20 for the language 'es' on the MKQA dataset?*  gold = **E 5 mistral-7b**. Top chunk retrieved: "97.4 99.1 99.0 96.8 91.0 100.0 All 96.4 98.0 98.9 92.1 92.9 95.6 98.4 95.6 95.2 92.5 98.0 96.0 96.7 97.2 99.4 99.2 97.6 92.3 99.2 Table 12: Recall@100 on the de". Inspect: `python scripts/real_eval.py --inspect "academic_2402.03216v4.pdf#17"`
- academic_2402.03216v4.pdf p6 (table): *What is the average nDCG@10 performance of the Multi-vec method in the MIRACL dev set?*  gold = **70.5**. Top chunk retrieved: "of RetroMAE + Unsup + Fine-tune 69.2 computational resources and model efficiency. The performance of our model on very long documents Table 6: Ablation study o". Inspect: `python scripts/real_eval.py --inspect "academic_2402.03216v4.pdf#6"`
- academic_2402.03216v4.pdf p18 (table): *What is the nDCG@10 score for the 'Dense' model in the 'M3-w.skd' configuration for the Hindi language?*  gold = **59.5**. Top chunk retrieved: "65.0 64.7 57.9 63.8 86.8 83.9 52.2 75.5 60.1 55.7 85.4 73.8 44.7 40.0 M3-w.o.long Dense-w.o.long 8192 41.2 35.4 35.2 37.5 64.0 59.3 28.8 53.1 41.7 29.8 63.5 51.". Inspect: `python scripts/real_eval.py --inspect "academic_2402.03216v4.pdf#18"`

## Reading the numbers
- *recall*: share of questions whose answer text was in a retrieved chunk of the right page.
- *regret*: oracle recall minus routed recall at the same spend (0 = perfect choices).
- *router = synthetic* is the router trained only on generated documents; *real* is trained on the real calibration documents.
- *parse_f1_* in pages.csv: overlap of words/numbers between what a path read and the page's ground-truth text.