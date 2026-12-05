# Real-document run: real3

Calibration: 379 pages, 141 questions. Test: 262 pages, 106 questions. 68 test pages have no text layer.

## Setups (all numbers on the test documents)

| setup | router | budget | recall | regret_vs_oracle | chunk_recall | sql_hit | mrr10 | sec | sec_per_1k_pages | pct_fast | pct_medium | pct_heavy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fast_everywhere | - |  | 0.585 |  | 0.585 | 0.000 | 0.400 | 0.950 | 3.624 | 100.000 | 0.000 | 0.000 |
| medium_everywhere | - |  | 0.547 |  | 0.547 | 0.000 | 0.377 | 41.910 | 159.960 | 0.000 | 100.000 | 0.000 |
| heavy_everywhere | - |  | 0.660 |  | 0.660 | 0.000 | 0.494 | 288.316 | 1100.442 | 0.000 | 0.000 | 100.000 |
| doc_rule | - |  | 0.708 |  | 0.708 | 0.000 | 0.526 | 271.267 | 1035.370 | 41.603 | 0.000 | 58.397 |
| page_routed | real | 0.050 | 0.575 | 0.142 | 0.575 | 0.000 | 0.382 | 27.669 | 105.607 | 93.511 | 0.000 | 6.489 |
| oracle | real | 0.050 | 0.717 |  | 0.717 | 0.000 | 0.485 | 18.552 | 70.808 | 95.802 | 0.000 | 4.198 |
| doc_routed | real | 0.050 | 0.575 | 0.142 | 0.575 | 0.000 | 0.385 | 23.494 | 89.670 | 88.550 | 0.000 | 11.450 |
| page_routed | real | 0.150 | 0.604 | 0.132 | 0.604 | 0.000 | 0.407 | 54.588 | 208.350 | 87.786 | 0.000 | 12.214 |
| oracle | real | 0.150 | 0.736 |  | 0.736 | 0.000 | 0.511 | 26.969 | 102.934 | 94.656 | 0.000 | 5.344 |
| doc_routed | real | 0.150 | 0.575 | 0.160 | 0.575 | 0.000 | 0.399 | 57.595 | 219.830 | 82.061 | 0.000 | 17.939 |
| page_routed | real | 0.300 | 0.651 | 0.085 | 0.651 | 0.000 | 0.462 | 94.672 | 361.345 | 79.389 | 0.000 | 20.611 |
| oracle | real | 0.300 | 0.736 |  | 0.736 | 0.000 | 0.511 | 26.969 | 102.934 | 94.656 | 0.000 | 5.344 |
| doc_routed | real | 0.300 | 0.604 | 0.132 | 0.604 | 0.000 | 0.424 | 101.271 | 386.530 | 67.557 | 0.000 | 32.443 |
| page_routed | real | 0.500 | 0.689 | 0.047 | 0.689 | 0.000 | 0.496 | 161.364 | 615.894 | 66.794 | 0.000 | 33.206 |
| oracle | real | 0.500 | 0.736 |  | 0.736 | 0.000 | 0.511 | 26.969 | 102.934 | 94.656 | 0.000 | 5.344 |
| doc_routed | real | 0.500 | 0.679 | 0.057 | 0.679 | 0.000 | 0.493 | 159.791 | 609.888 | 62.214 | 0.000 | 37.786 |
| page_routed | real | 0.700 | 0.689 | 0.047 | 0.689 | 0.000 | 0.496 | 161.364 | 615.894 | 66.794 | 0.000 | 33.206 |
| oracle | real | 0.700 | 0.736 |  | 0.736 | 0.000 | 0.511 | 26.969 | 102.934 | 94.656 | 0.000 | 5.344 |
| doc_routed | real | 0.700 | 0.689 | 0.047 | 0.689 | 0.000 | 0.501 | 217.238 | 829.152 | 27.863 | 0.000 | 72.137 |
| page_routed | synthetic | 0.050 | 0.519 | 0.208 | 0.519 | 0.000 | 0.378 | 30.490 | 116.372 | 61.450 | 38.550 | 0.000 |
| oracle | synthetic | 0.050 | 0.726 |  | 0.726 | 0.000 | 0.487 | 21.179 | 80.836 | 95.420 | 0.000 | 4.580 |
| doc_routed | synthetic | 0.050 | 0.557 | 0.170 | 0.557 | 0.000 | 0.377 | 38.875 | 148.378 | 73.664 | 26.336 | 0.000 |
| page_routed | synthetic | 0.150 | 0.557 | 0.179 | 0.557 | 0.000 | 0.394 | 73.021 | 278.707 | 40.076 | 51.527 | 8.397 |
| oracle | synthetic | 0.150 | 0.736 |  | 0.736 | 0.000 | 0.511 | 26.969 | 102.934 | 94.656 | 0.000 | 5.344 |
| doc_routed | synthetic | 0.150 | 0.519 | 0.217 | 0.519 | 0.000 | 0.364 | 73.429 | 280.264 | 40.840 | 55.725 | 3.435 |
| page_routed | synthetic | 0.300 | 0.557 | 0.179 | 0.557 | 0.000 | 0.396 | 146.891 | 560.651 | 29.008 | 41.221 | 29.771 |
| oracle | synthetic | 0.300 | 0.736 |  | 0.736 | 0.000 | 0.511 | 26.969 | 102.934 | 94.656 | 0.000 | 5.344 |
| doc_routed | synthetic | 0.300 | 0.547 | 0.189 | 0.547 | 0.000 | 0.386 | 121.421 | 463.440 | 24.427 | 51.908 | 23.664 |
| page_routed | synthetic | 0.500 | 0.594 | 0.142 | 0.594 | 0.000 | 0.423 | 198.627 | 758.118 | 19.466 | 40.076 | 40.458 |
| oracle | synthetic | 0.500 | 0.736 |  | 0.736 | 0.000 | 0.511 | 26.969 | 102.934 | 94.656 | 0.000 | 5.344 |
| doc_routed | synthetic | 0.500 | 0.575 | 0.160 | 0.575 | 0.000 | 0.403 | 183.113 | 698.906 | 19.847 | 16.412 | 63.740 |
| page_routed | synthetic | 0.700 | 0.660 | 0.075 | 0.660 | 0.000 | 0.487 | 246.893 | 942.340 | 9.924 | 39.313 | 50.763 |
| oracle | synthetic | 0.700 | 0.736 |  | 0.736 | 0.000 | 0.511 | 26.969 | 102.934 | 94.656 | 0.000 | 5.344 |
| doc_routed | synthetic | 0.700 | 0.651 | 0.085 | 0.651 | 0.000 | 0.474 | 222.999 | 851.139 | 7.634 | 40.840 | 51.527 |
| random_pages | - | 0.150 | 0.591 |  | 0.591 | 0.000 | 0.405 | 57.035 | 217.690 | 59.415 | 24.300 | 16.285 |
| random_pages | - | 0.300 | 0.594 |  | 0.594 | 0.000 | 0.400 | 103.594 | 395.395 | 50.509 | 20.229 | 29.262 |
| random_pages | - | 0.500 | 0.635 |  | 0.635 | 0.000 | 0.433 | 157.142 | 599.777 | 36.132 | 14.758 | 49.109 |

## Router quality on real pages

| router | auc_gain_medium | spearman_cost_medium | spearman_textgain_medium | auc_gain_heavy | spearman_cost_heavy | spearman_textgain_heavy |
|---|---|---|---|---|---|---|
| real |  | 0.920 |  | 0.843 | 0.916 | 0.678 |
| synthetic |  | -0.437 |  | 0.784 | 0.364 | 0.441 |

## What each path can find

| path | questions_answered | of | total_seconds |
|---|---|---|---|
| fast | 77 | 106 | 0.900 |
| medium | 76 | 106 | 41.900 |
| heavy | 95 | 106 | 288.300 |

## Worked example 1: pages where heavy reading saved answers (fast missed them)

- **manual_DUDE_2fa10a3586663bd64632c44a7113c166.pdf#6** (page 7, table): fast found 0, heavy found 2 of 2; heavy cost 0.87s vs fast 0.0002s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_2fa10a3586663bd64632c44a7113c166.pdf#7"`
- **finance_DUDE_2accf320e30670fe3aa588db1d011b9a.pdf#10** (page 11, table): fast found 0, heavy found 2 of 2; heavy cost 1.60s vs fast 0.0014s; real router predicted gain 0.02. Inspect: `python scripts/real_eval.py --inspect "finance_DUDE_2accf320e30670fe3aa588db1d011b9a.pdf#11"`
- **textbook_chem-323236.pdf_183.pdf#0** (page 1, table): fast found 0, heavy found 2 of 2; heavy cost 3.78s vs fast 0.0002s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "textbook_chem-323236.pdf_183.pdf#1"`
- **manual_DUDE_2fa10a3586663bd64632c44a7113c166.pdf#10** (page 11, table): fast found 0, heavy found 2 of 2; heavy cost 1.17s vs fast 0.0002s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_2fa10a3586663bd64632c44a7113c166.pdf#11"`
- **academic_DUDE_30608a90fc85ee4a76f322ea5e11de22.pdf#8** (page 9, table): fast found 0, heavy found 2 of 2; heavy cost 1.65s vs fast 0.0002s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "academic_DUDE_30608a90fc85ee4a76f322ea5e11de22.pdf#9"`
- **manual_DUDE_5f584f24294d615bd09f9b91486f1191.pdf#13** (page 14, table): fast found 0, heavy found 1 of 1; heavy cost 2.74s vs fast 0.0002s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_5f584f24294d615bd09f9b91486f1191.pdf#14"`

## Worked example 2: questions that even heavy-everywhere missed

- academic_2310.11511v1.pdf p4 (table): *What is the output of the ISREL reflection token in SELF-RAG?*  gold = **{relevant, irrelevant}**. Top chunk retrieved: "the model-predicted reflection tokens about ISREL and ISSUP match their inspections (e.g., whether the fully supported output is supported by the cited evidence". Inspect: `python scripts/real_eval.py --inspect "academic_2310.11511v1.pdf#4"`
- academic_2405.14831v1.pdf p5 (table): *What is the number of unique nodes in the 2WikiMultiHopQA dataset used in the experimental setup?*  gold = **42,694**. Top chunk retrieved: "si before PPR; this allows us to modulate each of their neighborhood’s probability as well as their own. We illustrate node specificity in Figure 2 through rela". Inspect: `python scripts/real_eval.py --inspect "academic_2405.14831v1.pdf#5"`
- academic_2405.14831v1.pdf p23 (table): *Which war film based on a non-fiction book was directed by someone famous in the science fiction and crime genres according to HippoRAG?*  gold = **Black Hawk Down**. Top chunk retrieved: "the relevant mechanism even though no passage in the curated dataset explicitly stated this. Table 9: Ranking result examples for different approaches on severa". Inspect: `python scripts/real_eval.py --inspect "academic_2405.14831v1.pdf#23"`
- academic_2405.14831v1.pdf p24 (table): *What is the R@5 performance of HippoRAG with ColBERTv2 on the 2Wiki dataset as shown in Table 12?*  gold = **89.1**. Top chunk retrieved: "coast Sergio Villanueva Francisco de Eliza (navigator) of the continental region where César Gaytan Exploration of N. America Sergio Villanueva would Faustino R". Inspect: `python scripts/real_eval.py --inspect "academic_2405.14831v1.pdf#24"`
- academic_DUDE_ff137dd365601fad6b0cd963947bd17f.pdf p5 (text): *What was the duration of flaring at the Flint Hills Resources Corpus Christi West refinery on August 6 due to a power outage?*  gold = **1.5 hours**. Top chunk retrieved: "OPIS, A DOW JONES COMPANY | REFINERY MAINTENANCE REPORT shutdown of multiple units at Flint Hills Resources Corpus Christi As previously reported, an external p". Inspect: `python scripts/real_eval.py --inspect "academic_DUDE_ff137dd365601fad6b0cd963947bd17f.pdf#5"`
- administration_DUDE_6a20828592382b248eeaa7a9b20ce8ec.pdf p6 (text): *What is the commission rate that a receiver can retain from the income collected from the property?*  gold = **5%**. Top chunk retrieved: "of any receiver appointed ; by us. The receiver is considered to be your agent and not ours and his defaults are considered to be solely your defaults. The rece". Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_6a20828592382b248eeaa7a9b20ce8ec.pdf#6"`

## Reading the numbers
- *recall*: share of questions whose answer text was in a retrieved chunk of the right page.
- *regret*: oracle recall minus routed recall at the same spend (0 = perfect choices).
- *router = synthetic* is the router trained only on generated documents; *real* is trained on the real calibration documents.
- *parse_f1_* in pages.csv: overlap of words/numbers between what a path read and the page's ground-truth text.