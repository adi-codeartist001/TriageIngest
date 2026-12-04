# Real-document run: real

Calibration: 276 pages, 134 questions. Test: 275 pages, 139 questions. 56 test pages have no text layer.

## Setups (all numbers on the test documents)

| setup | router | budget | recall | regret_vs_oracle | chunk_recall | sql_hit | mrr10 | sec | sec_per_1k_pages | pct_fast | pct_medium | pct_heavy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fast_everywhere | - |  | 0.626 |  | 0.626 | 0.000 | 0.510 | 0.529 | 1.925 | 100.000 | 0.000 | 0.000 |
| medium_everywhere | - |  | 0.590 |  | 0.590 | 0.000 | 0.480 | 23.731 | 86.294 | 0.000 | 100.000 | 0.000 |
| heavy_everywhere | - |  | 0.698 |  | 0.698 | 0.000 | 0.533 | 257.664 | 936.959 | 0.000 | 0.000 | 100.000 |
| doc_rule | - |  | 0.698 |  | 0.698 | 0.000 | 0.535 | 245.968 | 894.429 | 32.727 | 4.364 | 62.909 |
| page_routed | real | 0.050 | 0.669 | 0.029 | 0.669 | 0.000 | 0.544 | 13.396 | 48.711 | 94.909 | 0.000 | 5.091 |
| oracle | real | 0.050 | 0.698 |  | 0.698 | 0.000 | 0.570 | 10.483 | 38.122 | 97.091 | 0.000 | 2.909 |
| doc_routed | real | 0.050 | 0.655 | 0.043 | 0.655 | 0.000 | 0.529 | 10.644 | 38.705 | 86.909 | 0.000 | 13.091 |
| page_routed | real | 0.150 | 0.676 | 0.065 | 0.676 | 0.000 | 0.551 | 41.084 | 149.396 | 88.727 | 0.000 | 11.273 |
| oracle | real | 0.150 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.017 | 76.427 | 94.909 | 0.000 | 5.091 |
| doc_routed | real | 0.150 | 0.705 | 0.036 | 0.705 | 0.000 | 0.564 | 32.587 | 118.498 | 80.364 | 0.000 | 19.636 |
| page_routed | real | 0.300 | 0.691 | 0.050 | 0.691 | 0.000 | 0.561 | 81.944 | 297.980 | 80.000 | 0.000 | 20.000 |
| oracle | real | 0.300 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.017 | 76.427 | 94.909 | 0.000 | 5.091 |
| doc_routed | real | 0.300 | 0.691 | 0.050 | 0.691 | 0.000 | 0.558 | 86.908 | 316.030 | 70.182 | 0.000 | 29.818 |
| page_routed | real | 0.500 | 0.691 | 0.050 | 0.691 | 0.000 | 0.561 | 81.944 | 297.980 | 80.000 | 0.000 | 20.000 |
| oracle | real | 0.500 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.017 | 76.427 | 94.909 | 0.000 | 5.091 |
| doc_routed | real | 0.500 | 0.734 | 0.007 | 0.734 | 0.000 | 0.571 | 131.501 | 478.185 | 57.455 | 0.000 | 42.545 |
| page_routed | real | 0.700 | 0.691 | 0.050 | 0.691 | 0.000 | 0.561 | 81.944 | 297.980 | 80.000 | 0.000 | 20.000 |
| oracle | real | 0.700 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.017 | 76.427 | 94.909 | 0.000 | 5.091 |
| doc_routed | real | 0.700 | 0.734 | 0.007 | 0.734 | 0.000 | 0.571 | 131.501 | 478.185 | 57.455 | 0.000 | 42.545 |
| page_routed | real_q | 0.050 | 0.612 | 0.108 | 0.612 | 0.000 | 0.504 | 18.984 | 69.031 | 93.455 | 0.000 | 6.545 |
| oracle | real_q | 0.050 | 0.719 |  | 0.719 | 0.000 | 0.582 | 15.219 | 55.341 | 96.000 | 0.000 | 4.000 |
| doc_routed | real_q | 0.050 | 0.647 | 0.072 | 0.647 | 0.000 | 0.517 | 12.863 | 46.775 | 89.091 | 0.000 | 10.909 |
| page_routed | real_q | 0.150 | 0.612 | 0.129 | 0.612 | 0.000 | 0.509 | 48.519 | 176.433 | 87.273 | 0.000 | 12.727 |
| oracle | real_q | 0.150 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.017 | 76.427 | 94.909 | 0.000 | 5.091 |
| doc_routed | real_q | 0.150 | 0.647 | 0.094 | 0.647 | 0.000 | 0.528 | 46.758 | 170.027 | 78.909 | 0.000 | 21.091 |
| page_routed | real_q | 0.300 | 0.683 | 0.058 | 0.683 | 0.000 | 0.559 | 86.011 | 312.768 | 77.818 | 0.000 | 22.182 |
| oracle | real_q | 0.300 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.017 | 76.427 | 94.909 | 0.000 | 5.091 |
| doc_routed | real_q | 0.300 | 0.691 | 0.050 | 0.691 | 0.000 | 0.558 | 87.084 | 316.671 | 68.364 | 0.000 | 31.636 |
| page_routed | real_q | 0.500 | 0.683 | 0.058 | 0.683 | 0.000 | 0.559 | 92.512 | 336.407 | 76.727 | 0.000 | 23.273 |
| oracle | real_q | 0.500 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.017 | 76.427 | 94.909 | 0.000 | 5.091 |
| doc_routed | real_q | 0.500 | 0.741 | 0.000 | 0.741 | 0.000 | 0.573 | 138.877 | 505.006 | 49.455 | 0.000 | 50.545 |
| page_routed | real_q | 0.700 | 0.683 | 0.058 | 0.683 | 0.000 | 0.559 | 92.512 | 336.407 | 76.727 | 0.000 | 23.273 |
| oracle | real_q | 0.700 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.017 | 76.427 | 94.909 | 0.000 | 5.091 |
| doc_routed | real_q | 0.700 | 0.741 | 0.000 | 0.741 | 0.000 | 0.570 | 171.832 | 624.844 | 45.091 | 0.000 | 54.909 |
| page_routed | synthetic | 0.050 | 0.597 | 0.129 | 0.597 | 0.000 | 0.491 | 19.985 | 72.674 | 58.909 | 41.091 | 0.000 |
| oracle | synthetic | 0.050 | 0.727 |  | 0.727 | 0.000 | 0.585 | 16.883 | 61.393 | 95.636 | 0.000 | 4.364 |
| doc_routed | synthetic | 0.050 | 0.604 | 0.122 | 0.604 | 0.000 | 0.507 | 32.407 | 117.843 | 69.091 | 29.818 | 1.091 |
| page_routed | synthetic | 0.150 | 0.619 | 0.122 | 0.619 | 0.000 | 0.509 | 69.582 | 253.024 | 40.364 | 46.182 | 13.455 |
| oracle | synthetic | 0.150 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.017 | 76.427 | 94.909 | 0.000 | 5.091 |
| doc_routed | synthetic | 0.150 | 0.597 | 0.144 | 0.597 | 0.000 | 0.484 | 39.393 | 143.247 | 39.636 | 59.273 | 1.091 |
| page_routed | synthetic | 0.300 | 0.676 | 0.065 | 0.676 | 0.000 | 0.559 | 117.087 | 425.771 | 30.545 | 43.636 | 25.818 |
| oracle | synthetic | 0.300 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.017 | 76.427 | 94.909 | 0.000 | 5.091 |
| doc_routed | synthetic | 0.300 | 0.597 | 0.144 | 0.597 | 0.000 | 0.492 | 86.488 | 314.502 | 24.364 | 60.000 | 15.636 |
| page_routed | synthetic | 0.500 | 0.683 | 0.058 | 0.683 | 0.000 | 0.547 | 151.949 | 552.542 | 22.182 | 32.727 | 45.091 |
| oracle | synthetic | 0.500 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.017 | 76.427 | 94.909 | 0.000 | 5.091 |
| doc_routed | synthetic | 0.500 | 0.676 | 0.065 | 0.676 | 0.000 | 0.535 | 136.999 | 498.179 | 18.182 | 43.273 | 38.545 |
| page_routed | synthetic | 0.700 | 0.698 | 0.043 | 0.698 | 0.000 | 0.565 | 191.841 | 697.603 | 14.182 | 29.818 | 56.000 |
| oracle | synthetic | 0.700 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.017 | 76.427 | 94.909 | 0.000 | 5.091 |
| doc_routed | synthetic | 0.700 | 0.691 | 0.050 | 0.691 | 0.000 | 0.537 | 174.241 | 633.603 | 10.545 | 36.727 | 52.727 |
| random_pages | - | 0.150 | 0.650 |  | 0.650 | 0.000 | 0.532 | 48.542 | 176.517 | 64.242 | 16.485 | 19.273 |
| random_pages | - | 0.300 | 0.657 |  | 0.657 | 0.000 | 0.541 | 92.624 | 336.816 | 48.364 | 14.424 | 37.212 |
| random_pages | - | 0.500 | 0.676 |  | 0.676 | 0.000 | 0.549 | 151.853 | 552.194 | 32.606 | 9.455 | 57.939 |

## Router quality on real pages

| router | auc_gain_medium | spearman_cost_medium | spearman_textgain_medium | auc_gain_heavy | spearman_cost_heavy | spearman_textgain_heavy |
|---|---|---|---|---|---|---|
| real |  | 0.920 |  | 0.688 | 0.918 | 0.424 |
| real_q |  | 0.920 |  | 0.691 | 0.918 | 0.498 |
| synthetic |  | -0.506 |  | 0.651 | 0.195 | 0.345 |

## What each path can find

| path | questions_answered | of | total_seconds |
|---|---|---|---|
| fast | 105 | 139 | 0.500 |
| medium | 105 | 139 | 23.700 |
| heavy | 121 | 139 | 257.700 |

## Worked example 1: pages where heavy reading saved answers (fast missed them)

- **administration_DUDE_182228e839cfb822d19f389d502187be.pdf#1** (page 2, table): fast found 0, heavy found 4 of 4; heavy cost 1.40s vs fast 0.0001s; real router predicted gain 0.23. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_182228e839cfb822d19f389d502187be.pdf#2"`
- **law_DUDE_39dff27605b4806c75e7ae30609a05d0.pdf#6** (page 7, text): fast found 0, heavy found 2 of 2; heavy cost 2.03s vs fast 0.0024s; real router predicted gain 0.0. Inspect: `python scripts/real_eval.py --inspect "law_DUDE_39dff27605b4806c75e7ae30609a05d0.pdf#7"`
- **manual_DUDE_9dcd49e7703fe1e4fafaf8347038fd7e.pdf#4** (page 5, text): fast found 0, heavy found 1 of 1; heavy cost 1.73s vs fast 0.0002s; real router predicted gain 0.23. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_9dcd49e7703fe1e4fafaf8347038fd7e.pdf#5"`
- **textbook_DUDE_283e545ac2e75e9f03ceb3fde4b837db.pdf#3** (page 4, text): fast found 0, heavy found 1 of 1; heavy cost 1.02s vs fast 0.0006s; real router predicted gain 0.0. Inspect: `python scripts/real_eval.py --inspect "textbook_DUDE_283e545ac2e75e9f03ceb3fde4b837db.pdf#4"`
- **administration_DUDE_9e57a5bd3776724cf51dd67ef7c4617f.pdf#4** (page 5, text): fast found 0, heavy found 1 of 1; heavy cost 1.39s vs fast 0.0001s; real router predicted gain 0.23. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_9e57a5bd3776724cf51dd67ef7c4617f.pdf#5"`
- **administration_DUDE_9e57a5bd3776724cf51dd67ef7c4617f.pdf#3** (page 4, text): fast found 0, heavy found 1 of 1; heavy cost 1.28s vs fast 0.0002s; real router predicted gain 0.23. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_9e57a5bd3776724cf51dd67ef7c4617f.pdf#4"`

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