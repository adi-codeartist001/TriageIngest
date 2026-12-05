# Real-document run: real

Calibration: 276 pages, 134 questions. Test: 275 pages, 139 questions. 56 test pages have no text layer.

## Setups (all numbers on the test documents)

| setup | router | budget | recall | regret_vs_oracle | chunk_recall | sql_hit | mrr10 | sec | sec_per_1k_pages | pct_fast | pct_medium | pct_heavy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fast_everywhere | - |  | 0.626 |  | 0.626 | 0.000 | 0.510 | 1.074 | 3.905 | 100.000 | 0.000 | 0.000 |
| medium_everywhere | - |  | 0.590 |  | 0.590 | 0.000 | 0.480 | 23.767 | 86.427 | 0.000 | 100.000 | 0.000 |
| heavy_everywhere | - |  | 0.691 |  | 0.691 | 0.000 | 0.533 | 276.873 | 1006.812 | 0.000 | 0.000 | 100.000 |
| doc_rule | - |  | 0.705 |  | 0.705 | 0.000 | 0.539 | 264.590 | 962.145 | 32.727 | 4.364 | 62.909 |
| page_routed | real | 0.050 | 0.619 | 0.094 | 0.619 | 0.000 | 0.512 | 20.030 | 72.837 | 93.818 | 0.000 | 6.182 |
| oracle | real | 0.050 | 0.712 |  | 0.712 | 0.000 | 0.565 | 17.337 | 63.044 | 96.000 | 0.000 | 4.000 |
| doc_routed | real | 0.050 | 0.640 | 0.072 | 0.640 | 0.000 | 0.512 | 16.274 | 59.180 | 89.091 | 0.000 | 10.909 |
| page_routed | real | 0.150 | 0.626 | 0.115 | 0.626 | 0.000 | 0.526 | 55.681 | 202.475 | 88.000 | 0.000 | 12.000 |
| oracle | real | 0.150 | 0.741 |  | 0.741 | 0.000 | 0.598 | 30.352 | 110.369 | 94.182 | 0.000 | 5.818 |
| doc_routed | real | 0.150 | 0.640 | 0.101 | 0.640 | 0.000 | 0.531 | 51.230 | 186.291 | 84.000 | 0.000 | 16.000 |
| page_routed | real | 0.300 | 0.669 | 0.072 | 0.669 | 0.000 | 0.557 | 95.058 | 345.667 | 80.000 | 0.000 | 20.000 |
| oracle | real | 0.300 | 0.741 |  | 0.741 | 0.000 | 0.598 | 30.352 | 110.369 | 94.182 | 0.000 | 5.818 |
| doc_routed | real | 0.300 | 0.669 | 0.072 | 0.669 | 0.000 | 0.552 | 94.823 | 344.811 | 71.636 | 0.000 | 28.364 |
| page_routed | real | 0.500 | 0.683 | 0.058 | 0.683 | 0.000 | 0.568 | 111.145 | 404.163 | 76.727 | 0.000 | 23.273 |
| oracle | real | 0.500 | 0.741 |  | 0.741 | 0.000 | 0.598 | 30.352 | 110.369 | 94.182 | 0.000 | 5.818 |
| doc_routed | real | 0.500 | 0.734 | 0.007 | 0.734 | 0.000 | 0.578 | 141.794 | 515.613 | 52.000 | 0.000 | 48.000 |
| page_routed | real | 0.700 | 0.683 | 0.058 | 0.683 | 0.000 | 0.568 | 111.145 | 404.163 | 76.727 | 0.000 | 23.273 |
| oracle | real | 0.700 | 0.741 |  | 0.741 | 0.000 | 0.598 | 30.352 | 110.369 | 94.182 | 0.000 | 5.818 |
| doc_routed | real | 0.700 | 0.734 | 0.007 | 0.734 | 0.000 | 0.576 | 191.042 | 694.697 | 45.091 | 0.000 | 54.909 |
| page_routed | synthetic | 0.050 | 0.597 | 0.115 | 0.597 | 0.000 | 0.495 | 20.897 | 75.990 | 57.455 | 42.545 | 0.000 |
| oracle | synthetic | 0.050 | 0.712 |  | 0.712 | 0.000 | 0.565 | 17.337 | 63.044 | 96.000 | 0.000 | 4.000 |
| doc_routed | synthetic | 0.050 | 0.604 | 0.108 | 0.604 | 0.000 | 0.501 | 16.012 | 58.227 | 67.636 | 32.364 | 0.000 |
| page_routed | synthetic | 0.150 | 0.619 | 0.122 | 0.619 | 0.000 | 0.509 | 71.306 | 259.293 | 38.909 | 46.909 | 14.182 |
| oracle | synthetic | 0.150 | 0.741 |  | 0.741 | 0.000 | 0.598 | 30.352 | 110.369 | 94.182 | 0.000 | 5.818 |
| doc_routed | synthetic | 0.150 | 0.597 | 0.144 | 0.597 | 0.000 | 0.484 | 39.786 | 144.678 | 36.364 | 62.545 | 1.091 |
| page_routed | synthetic | 0.300 | 0.640 | 0.101 | 0.640 | 0.000 | 0.528 | 123.951 | 450.731 | 29.455 | 43.273 | 27.273 |
| oracle | synthetic | 0.300 | 0.741 |  | 0.741 | 0.000 | 0.598 | 30.352 | 110.369 | 94.182 | 0.000 | 5.818 |
| doc_routed | synthetic | 0.300 | 0.604 | 0.137 | 0.604 | 0.000 | 0.495 | 90.284 | 328.307 | 21.818 | 63.636 | 14.545 |
| page_routed | synthetic | 0.500 | 0.662 | 0.079 | 0.662 | 0.000 | 0.545 | 166.315 | 604.780 | 20.727 | 32.000 | 47.273 |
| oracle | synthetic | 0.500 | 0.741 |  | 0.741 | 0.000 | 0.598 | 30.352 | 110.369 | 94.182 | 0.000 | 5.818 |
| doc_routed | synthetic | 0.500 | 0.655 | 0.086 | 0.655 | 0.000 | 0.512 | 146.839 | 533.960 | 17.818 | 30.182 | 52.000 |
| page_routed | synthetic | 0.700 | 0.698 | 0.043 | 0.698 | 0.000 | 0.565 | 214.906 | 781.478 | 12.000 | 30.909 | 57.091 |
| oracle | synthetic | 0.700 | 0.741 |  | 0.741 | 0.000 | 0.598 | 30.352 | 110.369 | 94.182 | 0.000 | 5.818 |
| doc_routed | synthetic | 0.700 | 0.683 | 0.058 | 0.683 | 0.000 | 0.520 | 206.041 | 749.239 | 10.545 | 27.636 | 61.818 |
| random_pages | - | 0.150 | 0.652 |  | 0.652 | 0.000 | 0.532 | 50.466 | 183.513 | 62.667 | 17.455 | 19.879 |
| random_pages | - | 0.300 | 0.647 |  | 0.647 | 0.000 | 0.536 | 98.959 | 359.851 | 48.364 | 14.788 | 36.848 |
| random_pages | - | 0.500 | 0.667 |  | 0.667 | 0.000 | 0.536 | 162.719 | 591.704 | 32.727 | 9.333 | 57.939 |

## Router quality on real pages

| router | auc_gain_medium | spearman_cost_medium | spearman_textgain_medium | auc_gain_heavy | spearman_cost_heavy | spearman_textgain_heavy |
|---|---|---|---|---|---|---|
| real |  | 0.919 |  | 0.725 | 0.917 | 0.485 |
| synthetic |  | -0.507 |  | 0.671 | 0.238 | 0.336 |

## What each path can find

| path | questions_answered | of | total_seconds |
|---|---|---|---|
| fast | 105 | 139 | 1.100 |
| medium | 105 | 139 | 23.800 |
| heavy | 123 | 139 | 276.900 |

## Worked example 1: pages where heavy reading saved answers (fast missed them)

- **administration_DUDE_182228e839cfb822d19f389d502187be.pdf#1** (page 2, table): fast found 0, heavy found 4 of 4; heavy cost 1.63s vs fast 0.0032s; real router predicted gain 0.32. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_182228e839cfb822d19f389d502187be.pdf#2"`
- **law_DUDE_39dff27605b4806c75e7ae30609a05d0.pdf#6** (page 7, text): fast found 0, heavy found 2 of 2; heavy cost 2.03s vs fast 0.0024s; real router predicted gain 0.0. Inspect: `python scripts/real_eval.py --inspect "law_DUDE_39dff27605b4806c75e7ae30609a05d0.pdf#7"`
- **manual_DUDE_9dcd49e7703fe1e4fafaf8347038fd7e.pdf#4** (page 5, text): fast found 0, heavy found 1 of 1; heavy cost 2.11s vs fast 0.0130s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_9dcd49e7703fe1e4fafaf8347038fd7e.pdf#5"`
- **manual_DUDE_9dcd49e7703fe1e4fafaf8347038fd7e.pdf#2** (page 3, table): fast found 0, heavy found 1 of 1; heavy cost 3.31s vs fast 0.0091s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_9dcd49e7703fe1e4fafaf8347038fd7e.pdf#3"`
- **textbook_DUDE_283e545ac2e75e9f03ceb3fde4b837db.pdf#3** (page 4, text): fast found 0, heavy found 1 of 1; heavy cost 1.02s vs fast 0.0006s; real router predicted gain 0.0. Inspect: `python scripts/real_eval.py --inspect "textbook_DUDE_283e545ac2e75e9f03ceb3fde4b837db.pdf#4"`
- **administration_DUDE_9e57a5bd3776724cf51dd67ef7c4617f.pdf#4** (page 5, text): fast found 0, heavy found 1 of 1; heavy cost 1.72s vs fast 0.0017s; real router predicted gain 0.32. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_9e57a5bd3776724cf51dd67ef7c4617f.pdf#5"`

## Worked example 2: questions that even heavy-everywhere missed

- academic_2402.03216v4.pdf p17 (table): *What is the Recall@100 score for language 'zh' using the Multi-vec model on the MIRACL dataset?*  gold = **97.3**. Top chunk retrieved: "badly compared with other methods. This previous study (Izacard et al., 2022), we report Re- is because there are only very limited co-existed call@100 as the p". Inspect: `python scripts/real_eval.py --inspect "academic_2402.03216v4.pdf#17"`
- academic_2402.03216v4.pdf p18 (table): *Which model configuration achieved the highest average nDCG@10 score in the 'M3-w.o.skd' setting?*  gold = **Multi-vec**. Top chunk retrieved: "65.0 64.7 57.9 63.8 86.8 83.9 52.2 75.5 60.1 55.7 85.4 73.8 44.7 40.0 M3-w.o.long Dense-w.o.long 8192 41.2 35.4 35.2 37.5 64.0 59.3 28.8 53.1 41.7 29.8 63.5 51.". Inspect: `python scripts/real_eval.py --inspect "academic_2402.03216v4.pdf#18"`
- academic_2402.03216v4.pdf p17 (table): *Which model achieved the highest average Recall@20 score on the MKQA dataset for cross-lingual retrieval?*  gold = **Dense**. Top chunk retrieved: "97.4 99.1 99.0 96.8 91.0 100.0 All 96.4 98.0 98.9 92.1 92.9 95.6 98.4 95.6 95.2 92.5 98.0 96.0 96.7 97.2 99.4 99.2 97.6 92.3 99.2 Table 12: Recall@100 on the de". Inspect: `python scripts/real_eval.py --inspect "academic_2402.03216v4.pdf#17"`
- academic_2402.03216v4.pdf p6 (table): *What is the average nDCG@10 performance of the Multi-vec method in the MIRACL dev set?*  gold = **70.5**. Top chunk retrieved: "of RetroMAE + Unsup + Fine-tune 69.2 computational resources and model efficiency. The performance of our model on very long documents Table 6: Ablation study o". Inspect: `python scripts/real_eval.py --inspect "academic_2402.03216v4.pdf#6"`
- academic_2402.03216v4.pdf p18 (table): *What is the nDCG@10 score for the 'Dense' model in the 'M3-w.skd' configuration for the Hindi language?*  gold = **59.5**. Top chunk retrieved: "65.0 64.7 57.9 63.8 86.8 83.9 52.2 75.5 60.1 55.7 85.4 73.8 44.7 40.0 M3-w.o.long Dense-w.o.long 8192 41.2 35.4 35.2 37.5 64.0 59.3 28.8 53.1 41.7 29.8 63.5 51.". Inspect: `python scripts/real_eval.py --inspect "academic_2402.03216v4.pdf#18"`
- academic_2402.03216v4.pdf p18 (table): *What is the nDCG@10 score for the 'bn' language using the M3-w.skd model with the Multi-vec approach?*  gold = **81.0**. Top chunk retrieved: "marks such as MIRACL and MKQA, it is impor- tant to acknowledge that the generalizability of our approach to diverse datasets and real-world scenarios needs to ". Inspect: `python scripts/real_eval.py --inspect "academic_2402.03216v4.pdf#18"`

## Reading the numbers
- *recall*: share of questions whose answer text was in a retrieved chunk of the right page.
- *regret*: oracle recall minus routed recall at the same spend (0 = perfect choices).
- *router = synthetic* is the router trained only on generated documents; *real* is trained on the real calibration documents.
- *parse_f1_* in pages.csv: overlap of words/numbers between what a path read and the page's ground-truth text.