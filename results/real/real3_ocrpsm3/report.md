# Real-document run: real3

Calibration: 379 pages, 141 questions. Test: 262 pages, 106 questions. 68 test pages have no text layer.

## Setups (all numbers on the test documents)

| setup | router | budget | recall | regret_vs_oracle | chunk_recall | sql_hit | mrr10 | sec | sec_per_1k_pages | pct_fast | pct_medium | pct_heavy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fast_everywhere | - |  | 0.585 |  | 0.585 | 0.000 | 0.400 | 1.438 | 5.488 | 100.000 | 0.000 | 0.000 |
| medium_everywhere | - |  | 0.547 |  | 0.547 | 0.000 | 0.377 | 42.056 | 160.518 | 0.000 | 100.000 | 0.000 |
| heavy_everywhere | - |  | 0.670 |  | 0.670 | 0.000 | 0.498 | 284.993 | 1087.758 | 0.000 | 0.000 | 100.000 |
| doc_rule | - |  | 0.717 |  | 0.717 | 0.000 | 0.528 | 267.833 | 1022.263 | 41.603 | 0.000 | 58.397 |
| page_routed | real | 0.050 | 0.575 | 0.142 | 0.575 | 0.000 | 0.382 | 28.134 | 107.383 | 93.130 | 0.000 | 6.870 |
| oracle | real | 0.050 | 0.717 |  | 0.717 | 0.000 | 0.492 | 17.052 | 65.083 | 96.183 | 0.000 | 3.817 |
| doc_routed | real | 0.050 | 0.575 | 0.142 | 0.575 | 0.000 | 0.385 | 23.702 | 90.467 | 88.550 | 0.000 | 11.450 |
| page_routed | real | 0.150 | 0.604 | 0.132 | 0.604 | 0.000 | 0.407 | 57.020 | 217.632 | 87.023 | 0.000 | 12.977 |
| oracle | real | 0.150 | 0.736 |  | 0.736 | 0.000 | 0.510 | 21.821 | 83.286 | 95.420 | 0.000 | 4.580 |
| doc_routed | real | 0.150 | 0.632 | 0.104 | 0.632 | 0.000 | 0.440 | 53.998 | 206.099 | 85.115 | 0.000 | 14.885 |
| page_routed | real | 0.300 | 0.670 | 0.066 | 0.670 | 0.000 | 0.475 | 101.677 | 388.078 | 78.244 | 0.000 | 21.756 |
| oracle | real | 0.300 | 0.736 |  | 0.736 | 0.000 | 0.510 | 21.821 | 83.286 | 95.420 | 0.000 | 4.580 |
| doc_routed | real | 0.300 | 0.670 | 0.066 | 0.670 | 0.000 | 0.469 | 101.643 | 387.951 | 72.901 | 0.000 | 27.099 |
| page_routed | real | 0.500 | 0.689 | 0.047 | 0.689 | 0.000 | 0.502 | 158.979 | 606.789 | 66.794 | 0.000 | 33.206 |
| oracle | real | 0.500 | 0.736 |  | 0.736 | 0.000 | 0.510 | 21.821 | 83.286 | 95.420 | 0.000 | 4.580 |
| doc_routed | real | 0.500 | 0.670 | 0.066 | 0.670 | 0.000 | 0.492 | 164.299 | 627.095 | 51.527 | 0.000 | 48.473 |
| page_routed | real | 0.700 | 0.689 | 0.047 | 0.689 | 0.000 | 0.502 | 158.979 | 606.789 | 66.794 | 0.000 | 33.206 |
| oracle | real | 0.700 | 0.736 |  | 0.736 | 0.000 | 0.510 | 21.821 | 83.286 | 95.420 | 0.000 | 4.580 |
| doc_routed | real | 0.700 | 0.679 | 0.057 | 0.679 | 0.000 | 0.502 | 239.441 | 913.895 | 21.374 | 0.000 | 78.626 |
| page_routed | synthetic | 0.050 | 0.519 | 0.217 | 0.519 | 0.000 | 0.382 | 31.157 | 118.921 | 61.832 | 38.168 | 0.000 |
| oracle | synthetic | 0.050 | 0.736 |  | 0.736 | 0.000 | 0.510 | 21.821 | 83.286 | 95.420 | 0.000 | 4.580 |
| doc_routed | synthetic | 0.050 | 0.547 | 0.189 | 0.547 | 0.000 | 0.372 | 38.804 | 148.107 | 74.046 | 25.954 | 0.000 |
| page_routed | synthetic | 0.150 | 0.557 | 0.179 | 0.557 | 0.000 | 0.394 | 66.157 | 252.508 | 40.076 | 52.290 | 7.634 |
| oracle | synthetic | 0.150 | 0.736 |  | 0.736 | 0.000 | 0.510 | 21.821 | 83.286 | 95.420 | 0.000 | 4.580 |
| doc_routed | synthetic | 0.150 | 0.519 | 0.217 | 0.519 | 0.000 | 0.363 | 74.130 | 282.940 | 40.840 | 55.725 | 3.435 |
| page_routed | synthetic | 0.300 | 0.557 | 0.179 | 0.557 | 0.000 | 0.396 | 144.584 | 551.846 | 29.389 | 39.313 | 31.298 |
| oracle | synthetic | 0.300 | 0.736 |  | 0.736 | 0.000 | 0.510 | 21.821 | 83.286 | 95.420 | 0.000 | 4.580 |
| doc_routed | synthetic | 0.300 | 0.547 | 0.189 | 0.547 | 0.000 | 0.387 | 121.800 | 464.885 | 25.191 | 51.145 | 23.664 |
| page_routed | synthetic | 0.500 | 0.585 | 0.151 | 0.585 | 0.000 | 0.423 | 196.796 | 751.128 | 19.847 | 39.695 | 40.458 |
| oracle | synthetic | 0.500 | 0.736 |  | 0.736 | 0.000 | 0.510 | 21.821 | 83.286 | 95.420 | 0.000 | 4.580 |
| doc_routed | synthetic | 0.500 | 0.566 | 0.170 | 0.566 | 0.000 | 0.412 | 180.388 | 688.503 | 19.847 | 17.939 | 62.214 |
| page_routed | synthetic | 0.700 | 0.660 | 0.075 | 0.660 | 0.000 | 0.493 | 242.442 | 925.350 | 10.305 | 39.695 | 50.000 |
| oracle | synthetic | 0.700 | 0.736 |  | 0.736 | 0.000 | 0.510 | 21.821 | 83.286 | 95.420 | 0.000 | 4.580 |
| doc_routed | synthetic | 0.700 | 0.660 | 0.075 | 0.660 | 0.000 | 0.485 | 222.601 | 849.623 | 7.634 | 45.802 | 46.565 |
| random_pages | - | 0.150 | 0.582 |  | 0.582 | 0.000 | 0.402 | 56.889 | 217.134 | 59.542 | 24.555 | 15.903 |
| random_pages | - | 0.300 | 0.588 |  | 0.588 | 0.000 | 0.401 | 103.293 | 394.248 | 49.491 | 20.865 | 29.644 |
| random_pages | - | 0.500 | 0.619 |  | 0.619 | 0.000 | 0.432 | 156.842 | 598.635 | 34.606 | 15.013 | 50.382 |

## Router quality on real pages

| router | auc_gain_medium | spearman_cost_medium | spearman_textgain_medium | auc_gain_heavy | spearman_cost_heavy | spearman_textgain_heavy |
|---|---|---|---|---|---|---|
| real |  | 0.909 |  | 0.831 | 0.888 | 0.670 |
| synthetic |  | -0.441 |  | 0.772 | 0.364 | 0.435 |

## What each path can find

| path | questions_answered | of | total_seconds |
|---|---|---|---|
| fast | 77 | 106 | 1.400 |
| medium | 76 | 106 | 42.100 |
| heavy | 93 | 106 | 285.000 |

## Worked example 1: pages where heavy reading saved answers (fast missed them)

- **manual_DUDE_2fa10a3586663bd64632c44a7113c166.pdf#6** (page 7, table): fast found 0, heavy found 2 of 2; heavy cost 1.01s vs fast 0.0036s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_2fa10a3586663bd64632c44a7113c166.pdf#7"`
- **manual_DUDE_2fa10a3586663bd64632c44a7113c166.pdf#10** (page 11, table): fast found 0, heavy found 2 of 2; heavy cost 1.21s vs fast 0.0037s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_2fa10a3586663bd64632c44a7113c166.pdf#11"`
- **academic_DUDE_30608a90fc85ee4a76f322ea5e11de22.pdf#8** (page 9, table): fast found 0, heavy found 2 of 2; heavy cost 1.58s vs fast 0.0063s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "academic_DUDE_30608a90fc85ee4a76f322ea5e11de22.pdf#9"`
- **finance_DUDE_2accf320e30670fe3aa588db1d011b9a.pdf#10** (page 11, table): fast found 0, heavy found 2 of 2; heavy cost 1.60s vs fast 0.0014s; real router predicted gain 0.02. Inspect: `python scripts/real_eval.py --inspect "finance_DUDE_2accf320e30670fe3aa588db1d011b9a.pdf#11"`
- **textbook_chem-323236.pdf_183.pdf#0** (page 1, table): fast found 0, heavy found 2 of 2; heavy cost 4.01s vs fast 0.0050s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "textbook_chem-323236.pdf_183.pdf#1"`
- **academic_DUDE_30608a90fc85ee4a76f322ea5e11de22.pdf#13** (page 14, text): fast found 0, heavy found 1 of 1; heavy cost 1.61s vs fast 0.0062s; real router predicted gain 0.38. Inspect: `python scripts/real_eval.py --inspect "academic_DUDE_30608a90fc85ee4a76f322ea5e11de22.pdf#14"`

## Worked example 2: questions that even heavy-everywhere missed

- academic_2310.11511v1.pdf p4 (table): *What is the output of the ISREL reflection token in SELF-RAG?*  gold = **{relevant, irrelevant}**. Top chunk retrieved: "the model-predicted reflection tokens about ISREL and ISSUP match their inspections (e.g., whether the fully supported output is supported by the cited evidence". Inspect: `python scripts/real_eval.py --inspect "academic_2310.11511v1.pdf#4"`
- academic_2405.14831v1.pdf p5 (table): *What is the number of unique nodes in the 2WikiMultiHopQA dataset used in the experimental setup?*  gold = **42,694**. Top chunk retrieved: "si before PPR; this allows us to modulate each of their neighborhood’s probability as well as their own. We illustrate node specificity in Figure 2 through rela". Inspect: `python scripts/real_eval.py --inspect "academic_2405.14831v1.pdf#5"`
- academic_2405.14831v1.pdf p23 (table): *Which war film based on a non-fiction book was directed by someone famous in the science fiction and crime genres according to HippoRAG?*  gold = **Black Hawk Down**. Top chunk retrieved: "the relevant mechanism even though no passage in the curated dataset explicitly stated this. Table 9: Ranking result examples for different approaches on severa". Inspect: `python scripts/real_eval.py --inspect "academic_2405.14831v1.pdf#23"`
- academic_2405.14831v1.pdf p24 (table): *What is the R@5 performance of HippoRAG with ColBERTv2 on the 2Wiki dataset as shown in Table 12?*  gold = **89.1**. Top chunk retrieved: "coast Sergio Villanueva Francisco de Eliza (navigator) of the continental region where César Gaytan Exploration of N. America Sergio Villanueva would Faustino R". Inspect: `python scripts/real_eval.py --inspect "academic_2405.14831v1.pdf#24"`
- academic_DUDE_ff137dd365601fad6b0cd963947bd17f.pdf p5 (text): *What was the duration of flaring at the Flint Hills Resources Corpus Christi West refinery on August 6 due to a power outage?*  gold = **1.5 hours**. Top chunk retrieved: "OPIS, A DOW JONES COMPANY | REFINERY MAINTENANCE REPORT shutdown of multiple units at Flint Hills Resources Corpus Christi As previously reported, an external p". Inspect: `python scripts/real_eval.py --inspect "academic_DUDE_ff137dd365601fad6b0cd963947bd17f.pdf#5"`
- administration_DUDE_6a20828592382b248eeaa7a9b20ce8ec.pdf p6 (text): *What is the commission rate that a receiver can retain from the income collected from the property?*  gold = **5%**. Top chunk retrieved: "his defaults are considered to be solely your defaults. The receiver hae the right to: _ fi) Use any avaliable remedy (taken in your name or our name) to collec". Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_6a20828592382b248eeaa7a9b20ce8ec.pdf#6"`

## Reading the numbers
- *recall*: share of questions whose answer text was in a retrieved chunk of the right page.
- *regret*: oracle recall minus routed recall at the same spend (0 = perfect choices).
- *router = synthetic* is the router trained only on generated documents; *real* is trained on the real calibration documents.
- *parse_f1_* in pages.csv: overlap of words/numbers between what a path read and the page's ground-truth text.