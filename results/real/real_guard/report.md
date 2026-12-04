# Real-document run: real

Calibration: 276 pages, 134 questions. Test: 275 pages, 139 questions. 56 test pages have no text layer.

## Setups (all numbers on the test documents)

| setup | router | budget | recall | regret_vs_oracle | chunk_recall | sql_hit | mrr10 | sec | sec_per_1k_pages | pct_fast | pct_medium | pct_heavy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fast_everywhere | - |  | 0.626 |  | 0.626 | 0.000 | 0.510 | 0.522 | 1.897 | 100.000 | 0.000 | 0.000 |
| medium_everywhere | - |  | 0.590 |  | 0.590 | 0.000 | 0.480 | 22.476 | 81.732 | 0.000 | 100.000 | 0.000 |
| heavy_everywhere | - |  | 0.698 |  | 0.698 | 0.000 | 0.530 | 259.962 | 945.317 | 0.000 | 0.000 | 100.000 |
| doc_rule | - |  | 0.698 |  | 0.698 | 0.000 | 0.535 | 249.130 | 905.929 | 32.727 | 4.364 | 62.909 |
| page_routed | real | 0.050 | 0.612 | 0.108 | 0.612 | 0.000 | 0.504 | 18.888 | 68.683 | 93.455 | 0.000 | 6.545 |
| oracle | real | 0.050 | 0.719 |  | 0.719 | 0.000 | 0.582 | 15.211 | 55.314 | 96.000 | 0.000 | 4.000 |
| doc_routed | real | 0.050 | 0.647 | 0.072 | 0.647 | 0.000 | 0.517 | 12.891 | 46.877 | 89.091 | 0.000 | 10.909 |
| page_routed | real | 0.150 | 0.612 | 0.129 | 0.612 | 0.000 | 0.509 | 49.598 | 180.357 | 86.909 | 0.000 | 13.091 |
| oracle | real | 0.150 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.010 | 76.399 | 94.909 | 0.000 | 5.091 |
| doc_routed | real | 0.150 | 0.647 | 0.094 | 0.647 | 0.000 | 0.528 | 46.128 | 167.739 | 78.909 | 0.000 | 21.091 |
| page_routed | real | 0.300 | 0.683 | 0.058 | 0.683 | 0.000 | 0.559 | 85.916 | 312.420 | 77.818 | 0.000 | 22.182 |
| oracle | real | 0.300 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.010 | 76.399 | 94.909 | 0.000 | 5.091 |
| doc_routed | real | 0.300 | 0.691 | 0.050 | 0.691 | 0.000 | 0.558 | 86.810 | 315.673 | 68.364 | 0.000 | 31.636 |
| page_routed | real | 0.500 | 0.683 | 0.058 | 0.683 | 0.000 | 0.559 | 92.416 | 336.059 | 76.727 | 0.000 | 23.273 |
| oracle | real | 0.500 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.010 | 76.399 | 94.909 | 0.000 | 5.091 |
| doc_routed | real | 0.500 | 0.741 | 0.000 | 0.741 | 0.000 | 0.572 | 141.447 | 514.352 | 49.455 | 0.000 | 50.545 |
| page_routed | real | 0.700 | 0.683 | 0.058 | 0.683 | 0.000 | 0.559 | 92.416 | 336.059 | 76.727 | 0.000 | 23.273 |
| oracle | real | 0.700 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.010 | 76.399 | 94.909 | 0.000 | 5.091 |
| doc_routed | real | 0.700 | 0.741 | 0.000 | 0.741 | 0.000 | 0.566 | 174.402 | 634.190 | 45.091 | 0.000 | 54.909 |
| page_routed | synthetic | 0.050 | 0.597 | 0.129 | 0.597 | 0.000 | 0.491 | 19.535 | 71.037 | 58.909 | 40.727 | 0.364 |
| oracle | synthetic | 0.050 | 0.727 |  | 0.727 | 0.000 | 0.585 | 16.876 | 61.366 | 95.636 | 0.000 | 4.364 |
| doc_routed | synthetic | 0.050 | 0.604 | 0.122 | 0.604 | 0.000 | 0.507 | 32.416 | 117.876 | 69.091 | 29.818 | 1.091 |
| page_routed | synthetic | 0.150 | 0.619 | 0.122 | 0.619 | 0.000 | 0.509 | 70.789 | 257.415 | 40.000 | 46.545 | 13.455 |
| oracle | synthetic | 0.150 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.010 | 76.399 | 94.909 | 0.000 | 5.091 |
| doc_routed | synthetic | 0.150 | 0.597 | 0.144 | 0.597 | 0.000 | 0.482 | 21.615 | 78.602 | 37.818 | 62.182 | 0.000 |
| page_routed | synthetic | 0.300 | 0.662 | 0.079 | 0.662 | 0.000 | 0.550 | 118.437 | 430.681 | 30.545 | 44.727 | 24.727 |
| oracle | synthetic | 0.300 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.010 | 76.399 | 94.909 | 0.000 | 5.091 |
| doc_routed | synthetic | 0.300 | 0.597 | 0.144 | 0.597 | 0.000 | 0.491 | 89.548 | 325.631 | 22.545 | 63.636 | 13.818 |
| page_routed | synthetic | 0.500 | 0.683 | 0.058 | 0.683 | 0.000 | 0.543 | 155.855 | 566.745 | 22.182 | 30.545 | 47.273 |
| oracle | synthetic | 0.500 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.010 | 76.399 | 94.909 | 0.000 | 5.091 |
| doc_routed | synthetic | 0.500 | 0.676 | 0.065 | 0.676 | 0.000 | 0.535 | 140.636 | 511.405 | 17.818 | 45.091 | 37.091 |
| page_routed | synthetic | 0.700 | 0.691 | 0.050 | 0.691 | 0.000 | 0.561 | 195.725 | 711.726 | 13.818 | 31.273 | 54.909 |
| oracle | synthetic | 0.700 | 0.741 |  | 0.741 | 0.000 | 0.595 | 21.010 | 76.399 | 94.909 | 0.000 | 5.091 |
| doc_routed | synthetic | 0.700 | 0.691 | 0.050 | 0.691 | 0.000 | 0.533 | 177.227 | 644.462 | 10.545 | 34.909 | 54.545 |
| random_pages | - | 0.150 | 0.645 |  | 0.645 | 0.000 | 0.530 | 49.163 | 178.773 | 62.788 | 17.333 | 19.879 |
| random_pages | - | 0.300 | 0.657 |  | 0.657 | 0.000 | 0.541 | 94.105 | 342.200 | 49.576 | 13.576 | 36.848 |
| random_pages | - | 0.500 | 0.676 |  | 0.676 | 0.000 | 0.548 | 152.522 | 554.624 | 32.242 | 10.182 | 57.576 |

## Router quality on real pages

| router | auc_gain_medium | spearman_cost_medium | auc_gain_heavy | spearman_cost_heavy |
|---|---|---|---|---|
| real |  | 0.943 | 0.691 | 0.888 |
| synthetic |  | -0.591 | 0.651 | 0.153 |

## What each path can find

| path | questions_answered | of | total_seconds |
|---|---|---|---|
| fast | 105 | 139 | 0.500 |
| medium | 105 | 139 | 22.500 |
| heavy | 121 | 139 | 260.000 |

## Worked example 1: pages where heavy reading saved answers (fast missed them)

- **administration_DUDE_182228e839cfb822d19f389d502187be.pdf#1** (page 2, table): fast found 0, heavy found 4 of 4; heavy cost 1.40s vs fast 0.0001s; real router predicted gain 0.32. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_182228e839cfb822d19f389d502187be.pdf#2"`
- **law_DUDE_39dff27605b4806c75e7ae30609a05d0.pdf#6** (page 7, text): fast found 0, heavy found 2 of 2; heavy cost 2.03s vs fast 0.0024s; real router predicted gain 0.0. Inspect: `python scripts/real_eval.py --inspect "law_DUDE_39dff27605b4806c75e7ae30609a05d0.pdf#7"`
- **manual_DUDE_9dcd49e7703fe1e4fafaf8347038fd7e.pdf#4** (page 5, text): fast found 0, heavy found 1 of 1; heavy cost 1.73s vs fast 0.0002s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_9dcd49e7703fe1e4fafaf8347038fd7e.pdf#5"`
- **textbook_DUDE_283e545ac2e75e9f03ceb3fde4b837db.pdf#3** (page 4, text): fast found 0, heavy found 1 of 1; heavy cost 1.02s vs fast 0.0006s; real router predicted gain 0.0. Inspect: `python scripts/real_eval.py --inspect "textbook_DUDE_283e545ac2e75e9f03ceb3fde4b837db.pdf#4"`
- **administration_DUDE_9e57a5bd3776724cf51dd67ef7c4617f.pdf#4** (page 5, text): fast found 0, heavy found 1 of 1; heavy cost 1.39s vs fast 0.0001s; real router predicted gain 0.32. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_9e57a5bd3776724cf51dd67ef7c4617f.pdf#5"`
- **administration_DUDE_9e57a5bd3776724cf51dd67ef7c4617f.pdf#3** (page 4, text): fast found 0, heavy found 1 of 1; heavy cost 1.28s vs fast 0.0002s; real router predicted gain 0.32. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_9e57a5bd3776724cf51dd67ef7c4617f.pdf#4"`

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