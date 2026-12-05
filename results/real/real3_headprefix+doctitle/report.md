# Real-document run: real3

Calibration: 379 pages, 141 questions. Test: 262 pages, 106 questions. 68 test pages have no text layer.

## Setups (all numbers on the test documents)

| setup | router | budget | recall | regret_vs_oracle | chunk_recall | sql_hit | mrr10 | sec | sec_per_1k_pages | pct_fast | pct_medium | pct_heavy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fast_everywhere | - |  | 0.594 |  | 0.594 | 0.000 | 0.404 | 0.949 | 3.623 | 100.000 | 0.000 | 0.000 |
| medium_everywhere | - |  | 0.566 |  | 0.566 | 0.000 | 0.409 | 42.077 | 160.601 | 0.000 | 100.000 | 0.000 |
| heavy_everywhere | - |  | 0.679 |  | 0.679 | 0.000 | 0.484 | 287.536 | 1097.465 | 0.000 | 0.000 | 100.000 |
| doc_rule | - |  | 0.717 |  | 0.717 | 0.000 | 0.501 | 270.376 | 1031.970 | 41.603 | 0.000 | 58.397 |
| page_routed | real | 0.050 | 0.585 | 0.142 | 0.585 | 0.000 | 0.404 | 26.433 | 100.889 | 93.511 | 0.000 | 6.489 |
| oracle | real | 0.050 | 0.726 |  | 0.726 | 0.000 | 0.499 | 16.398 | 62.589 | 96.183 | 0.000 | 3.817 |
| doc_routed | real | 0.050 | 0.585 | 0.142 | 0.585 | 0.000 | 0.401 | 23.493 | 89.669 | 88.550 | 0.000 | 11.450 |
| page_routed | real | 0.150 | 0.613 | 0.142 | 0.613 | 0.000 | 0.417 | 54.936 | 209.679 | 87.405 | 0.000 | 12.595 |
| oracle | real | 0.150 | 0.755 |  | 0.755 | 0.000 | 0.530 | 26.968 | 102.933 | 94.656 | 0.000 | 5.344 |
| doc_routed | real | 0.150 | 0.585 | 0.170 | 0.585 | 0.000 | 0.395 | 57.595 | 219.829 | 82.061 | 0.000 | 17.939 |
| page_routed | real | 0.300 | 0.670 | 0.085 | 0.670 | 0.000 | 0.454 | 93.530 | 356.984 | 79.008 | 0.000 | 20.992 |
| oracle | real | 0.300 | 0.755 |  | 0.755 | 0.000 | 0.530 | 26.968 | 102.933 | 94.656 | 0.000 | 5.344 |
| doc_routed | real | 0.300 | 0.642 | 0.113 | 0.642 | 0.000 | 0.447 | 89.028 | 339.802 | 64.504 | 0.000 | 35.496 |
| page_routed | real | 0.500 | 0.717 | 0.038 | 0.717 | 0.000 | 0.482 | 159.415 | 608.455 | 67.176 | 0.000 | 32.824 |
| oracle | real | 0.500 | 0.755 |  | 0.755 | 0.000 | 0.530 | 26.968 | 102.933 | 94.656 | 0.000 | 5.344 |
| doc_routed | real | 0.500 | 0.698 | 0.057 | 0.698 | 0.000 | 0.475 | 159.790 | 609.887 | 62.214 | 0.000 | 37.786 |
| page_routed | real | 0.700 | 0.717 | 0.038 | 0.717 | 0.000 | 0.483 | 161.364 | 615.893 | 66.794 | 0.000 | 33.206 |
| oracle | real | 0.700 | 0.755 |  | 0.755 | 0.000 | 0.530 | 26.968 | 102.933 | 94.656 | 0.000 | 5.344 |
| doc_routed | real | 0.700 | 0.708 | 0.047 | 0.708 | 0.000 | 0.497 | 217.353 | 829.591 | 27.863 | 0.000 | 72.137 |
| page_routed | synthetic | 0.050 | 0.538 | 0.198 | 0.538 | 0.000 | 0.397 | 32.135 | 122.653 | 61.832 | 37.786 | 0.382 |
| oracle | synthetic | 0.050 | 0.736 |  | 0.736 | 0.000 | 0.502 | 21.179 | 80.835 | 95.420 | 0.000 | 4.580 |
| doc_routed | synthetic | 0.050 | 0.566 | 0.170 | 0.566 | 0.000 | 0.395 | 38.315 | 146.242 | 74.046 | 25.954 | 0.000 |
| page_routed | synthetic | 0.150 | 0.566 | 0.189 | 0.566 | 0.000 | 0.428 | 66.625 | 254.295 | 40.076 | 51.908 | 8.015 |
| oracle | synthetic | 0.150 | 0.755 |  | 0.755 | 0.000 | 0.530 | 26.968 | 102.933 | 94.656 | 0.000 | 5.344 |
| doc_routed | synthetic | 0.150 | 0.538 | 0.217 | 0.538 | 0.000 | 0.362 | 73.642 | 281.075 | 40.840 | 55.725 | 3.435 |
| page_routed | synthetic | 0.300 | 0.566 | 0.189 | 0.566 | 0.000 | 0.389 | 145.144 | 553.985 | 29.389 | 37.786 | 32.824 |
| oracle | synthetic | 0.300 | 0.755 |  | 0.755 | 0.000 | 0.530 | 26.968 | 102.933 | 94.656 | 0.000 | 5.344 |
| doc_routed | synthetic | 0.300 | 0.557 | 0.198 | 0.557 | 0.000 | 0.390 | 121.246 | 462.773 | 24.427 | 51.908 | 23.664 |
| page_routed | synthetic | 0.500 | 0.604 | 0.151 | 0.604 | 0.000 | 0.416 | 198.633 | 758.140 | 19.466 | 40.458 | 40.076 |
| oracle | synthetic | 0.500 | 0.755 |  | 0.755 | 0.000 | 0.530 | 26.968 | 102.933 | 94.656 | 0.000 | 5.344 |
| doc_routed | synthetic | 0.500 | 0.594 | 0.160 | 0.594 | 0.000 | 0.408 | 181.598 | 693.124 | 19.847 | 17.176 | 62.977 |
| page_routed | synthetic | 0.700 | 0.679 | 0.075 | 0.679 | 0.000 | 0.477 | 246.821 | 942.065 | 9.924 | 40.076 | 50.000 |
| oracle | synthetic | 0.700 | 0.755 |  | 0.755 | 0.000 | 0.530 | 26.968 | 102.933 | 94.656 | 0.000 | 5.344 |
| doc_routed | synthetic | 0.700 | 0.670 | 0.085 | 0.670 | 0.000 | 0.468 | 222.824 | 850.472 | 7.634 | 40.840 | 51.527 |
| random_pages | - | 0.150 | 0.597 |  | 0.597 | 0.000 | 0.415 | 56.241 | 214.661 | 59.415 | 24.682 | 15.903 |
| random_pages | - | 0.300 | 0.604 |  | 0.604 | 0.000 | 0.410 | 100.572 | 383.861 | 50.636 | 20.611 | 28.753 |
| random_pages | - | 0.500 | 0.635 |  | 0.635 | 0.000 | 0.423 | 153.154 | 584.558 | 34.478 | 15.522 | 50.000 |

## Router quality on real pages

| router | auc_gain_medium | spearman_cost_medium | spearman_textgain_medium | auc_gain_heavy | spearman_cost_heavy | spearman_textgain_heavy |
|---|---|---|---|---|---|---|
| real |  | 0.909 |  | 0.843 | 0.913 | 0.678 |
| synthetic |  | -0.441 |  | 0.784 | 0.366 | 0.441 |

## What each path can find

| path | questions_answered | of | total_seconds |
|---|---|---|---|
| fast | 77 | 106 | 0.900 |
| medium | 76 | 106 | 42.100 |
| heavy | 95 | 106 | 287.500 |

## Worked example 1: pages where heavy reading saved answers (fast missed them)

- **manual_DUDE_2fa10a3586663bd64632c44a7113c166.pdf#6** (page 7, table): fast found 0, heavy found 2 of 2; heavy cost 0.87s vs fast 0.0002s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_2fa10a3586663bd64632c44a7113c166.pdf#7"`
- **finance_DUDE_2accf320e30670fe3aa588db1d011b9a.pdf#10** (page 11, table): fast found 0, heavy found 2 of 2; heavy cost 1.60s vs fast 0.0014s; real router predicted gain 0.02. Inspect: `python scripts/real_eval.py --inspect "finance_DUDE_2accf320e30670fe3aa588db1d011b9a.pdf#11"`
- **textbook_chem-323236.pdf_183.pdf#0** (page 1, table): fast found 0, heavy found 2 of 2; heavy cost 3.78s vs fast 0.0002s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "textbook_chem-323236.pdf_183.pdf#1"`
- **manual_DUDE_2fa10a3586663bd64632c44a7113c166.pdf#10** (page 11, table): fast found 0, heavy found 2 of 2; heavy cost 1.17s vs fast 0.0002s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_2fa10a3586663bd64632c44a7113c166.pdf#11"`
- **academic_DUDE_30608a90fc85ee4a76f322ea5e11de22.pdf#8** (page 9, table): fast found 0, heavy found 2 of 2; heavy cost 1.65s vs fast 0.0002s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "academic_DUDE_30608a90fc85ee4a76f322ea5e11de22.pdf#9"`
- **manual_DUDE_5f584f24294d615bd09f9b91486f1191.pdf#13** (page 14, table): fast found 0, heavy found 1 of 1; heavy cost 2.74s vs fast 0.0002s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_5f584f24294d615bd09f9b91486f1191.pdf#14"`

## Worked example 2: questions that even heavy-everywhere missed

- academic_2310.11511v1.pdf p4 (table): *What is the output of the ISREL reflection token in SELF-RAG?*  gold = **{relevant, irrelevant}**. Top chunk retrieved: "Preprint. SELF-RAG: LEARNING TO RETRIEVE, GENERATE, AND CRITIQUE Preprint. 55 50 73 Pop Bio. 60 Perfomance | the model-predicted reflection tokens about ISREL a". Inspect: `python scripts/real_eval.py --inspect "academic_2310.11511v1.pdf#4"`
- academic_2405.14831v1.pdf p5 (table): *What is the number of unique nodes in the 2WikiMultiHopQA dataset used in the experimental setup?*  gold = **42,694**. Top chunk retrieved: "HippoRAG: Neurobiologically Inspired Long-Term Memory for Large Language After the query nodes are found, we run | si before PPR; this allows us to modulate eac". Inspect: `python scripts/real_eval.py --inspect "academic_2405.14831v1.pdf#5"`
- academic_2405.14831v1.pdf p23 (table): *Which war film based on a non-fiction book was directed by someone famous in the science fiction and crime genres according to HippoRAG?*  gold = **Black Hawk Down**. Top chunk retrieved: "HippoRAG: Neurobiologically Inspired Long-Term Memory for Large Language Finally, the third question is more similar to | the relevant mechanism even though no ". Inspect: `python scripts/real_eval.py --inspect "academic_2405.14831v1.pdf#23"`
- academic_2405.14831v1.pdf p24 (table): *What is the R@5 performance of HippoRAG with ColBERTv2 on the 2Wiki dataset as shown in Table 12?*  gold = **89.1**. Top chunk retrieved: "HippoRAG: Neurobiologically Inspired Long-Term Memory for Large Language F.2 Concepts vs. Context Tradeoff Given our method’s | coast Sergio Villanueva Francisc". Inspect: `python scripts/real_eval.py --inspect "academic_2405.14831v1.pdf#24"`
- academic_DUDE_ff137dd365601fad6b0cd963947bd17f.pdf p5 (text): *What was the duration of flaring at the Flint Hills Resources Corpus Christi West refinery on August 6 due to a power outage?*  gold = **1.5 hours**. Top chunk retrieved: "October 6, 2022 *Updated due to maintenance, with 6, the refinery experienced a power outage caused | OPIS, A DOW JONES COMPANY | REFINERY MAINTENANCE REPORT sh". Inspect: `python scripts/real_eval.py --inspect "academic_DUDE_ff137dd365601fad6b0cd963947bd17f.pdf#5"`
- administration_DUDE_6a20828592382b248eeaa7a9b20ce8ec.pdf p6 (text): *What is the commission rate that a receiver can retain from the income collected from the property?*  gold = **5%**. Top chunk retrieved: ": Page f Na Scotia 2anik~ Retail Collateral . . sy “ fo rage » 8. | of any receiver appointed ; by us. The receiver is considered to be your agent and not ours ". Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_6a20828592382b248eeaa7a9b20ce8ec.pdf#6"`

## Reading the numbers
- *recall*: share of questions whose answer text was in a retrieved chunk of the right page.
- *regret*: oracle recall minus routed recall at the same spend (0 = perfect choices).
- *router = synthetic* is the router trained only on generated documents; *real* is trained on the real calibration documents.
- *parse_f1_* in pages.csv: overlap of words/numbers between what a path read and the page's ground-truth text.