# Real-document run: real2

Calibration: 249 pages, 139 questions. Test: 286 pages, 120 questions. 58 test pages have no text layer.

## Setups (all numbers on the test documents)

| setup | router | budget | recall | regret_vs_oracle | chunk_recall | sql_hit | mrr10 | sec | sec_per_1k_pages | pct_fast | pct_medium | pct_heavy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fast_everywhere | - |  | 0.667 |  | 0.667 | 0.000 | 0.549 | 1.009 | 3.527 | 100.000 | 0.000 | 0.000 |
| medium_everywhere | - |  | 0.692 |  | 0.692 | 0.000 | 0.568 | 24.907 | 87.088 | 0.000 | 100.000 | 0.000 |
| heavy_everywhere | - |  | 0.708 |  | 0.708 | 0.000 | 0.620 | 295.865 | 1034.493 | 0.000 | 0.000 | 100.000 |
| doc_rule | - |  | 0.725 |  | 0.725 | 0.000 | 0.647 | 282.424 | 987.495 | 34.965 | 0.000 | 65.035 |
| page_routed | real | 0.050 | 0.683 | 0.067 | 0.683 | 0.000 | 0.563 | 21.334 | 74.594 | 94.755 | 0.000 | 5.245 |
| oracle | real | 0.050 | 0.750 |  | 0.750 | 0.000 | 0.614 | 14.557 | 50.899 | 97.552 | 0.000 | 2.448 |
| doc_routed | real | 0.050 | 0.650 | 0.100 | 0.650 | 0.000 | 0.532 | 25.782 | 90.146 | 92.308 | 0.000 | 7.692 |
| page_routed | real | 0.150 | 0.708 | 0.042 | 0.708 | 0.000 | 0.590 | 63.183 | 220.918 | 88.112 | 0.000 | 11.888 |
| oracle | real | 0.150 | 0.750 |  | 0.750 | 0.000 | 0.614 | 14.557 | 50.899 | 97.552 | 0.000 | 2.448 |
| doc_routed | real | 0.150 | 0.700 | 0.050 | 0.700 | 0.000 | 0.583 | 60.826 | 212.679 | 84.615 | 0.000 | 15.385 |
| page_routed | real | 0.300 | 0.733 | 0.017 | 0.733 | 0.000 | 0.611 | 116.424 | 407.078 | 79.021 | 0.000 | 20.979 |
| oracle | real | 0.300 | 0.750 |  | 0.750 | 0.000 | 0.614 | 14.557 | 50.899 | 97.552 | 0.000 | 2.448 |
| doc_routed | real | 0.300 | 0.733 | 0.017 | 0.733 | 0.000 | 0.602 | 122.280 | 427.552 | 62.587 | 0.000 | 37.413 |
| page_routed | real | 0.500 | 0.717 | 0.033 | 0.717 | 0.000 | 0.600 | 125.185 | 437.710 | 77.622 | 0.000 | 22.378 |
| oracle | real | 0.500 | 0.750 |  | 0.750 | 0.000 | 0.614 | 14.557 | 50.899 | 97.552 | 0.000 | 2.448 |
| doc_routed | real | 0.500 | 0.733 | 0.017 | 0.733 | 0.000 | 0.594 | 159.614 | 558.092 | 55.594 | 0.000 | 44.406 |
| page_routed | real | 0.700 | 0.717 | 0.033 | 0.717 | 0.000 | 0.600 | 125.185 | 437.710 | 77.622 | 0.000 | 22.378 |
| oracle | real | 0.700 | 0.750 |  | 0.750 | 0.000 | 0.614 | 14.557 | 50.899 | 97.552 | 0.000 | 2.448 |
| doc_routed | real | 0.700 | 0.742 | 0.008 | 0.742 | 0.000 | 0.626 | 217.301 | 759.795 | 37.063 | 0.000 | 62.937 |
| page_routed | synthetic | 0.050 | 0.675 | 0.075 | 0.675 | 0.000 | 0.554 | 22.313 | 78.018 | 57.692 | 42.308 | 0.000 |
| oracle | synthetic | 0.050 | 0.750 |  | 0.750 | 0.000 | 0.614 | 14.557 | 50.899 | 97.552 | 0.000 | 2.448 |
| doc_routed | synthetic | 0.050 | 0.642 | 0.108 | 0.642 | 0.000 | 0.532 | 18.157 | 63.486 | 67.832 | 32.168 | 0.000 |
| page_routed | synthetic | 0.150 | 0.683 | 0.067 | 0.683 | 0.000 | 0.557 | 45.067 | 157.578 | 33.566 | 58.741 | 7.692 |
| oracle | synthetic | 0.150 | 0.750 |  | 0.750 | 0.000 | 0.614 | 14.557 | 50.899 | 97.552 | 0.000 | 2.448 |
| doc_routed | synthetic | 0.150 | 0.650 | 0.100 | 0.650 | 0.000 | 0.542 | 46.033 | 160.954 | 36.713 | 61.189 | 2.098 |
| page_routed | synthetic | 0.300 | 0.675 | 0.075 | 0.675 | 0.000 | 0.548 | 108.487 | 379.325 | 23.776 | 54.196 | 22.028 |
| oracle | synthetic | 0.300 | 0.750 |  | 0.750 | 0.000 | 0.614 | 14.557 | 50.899 | 97.552 | 0.000 | 2.448 |
| doc_routed | synthetic | 0.300 | 0.683 | 0.067 | 0.683 | 0.000 | 0.559 | 94.187 | 329.327 | 15.385 | 71.329 | 13.287 |
| page_routed | synthetic | 0.500 | 0.675 | 0.075 | 0.675 | 0.000 | 0.561 | 154.734 | 541.029 | 14.336 | 45.105 | 40.559 |
| oracle | synthetic | 0.500 | 0.750 |  | 0.750 | 0.000 | 0.614 | 14.557 | 50.899 | 97.552 | 0.000 | 2.448 |
| doc_routed | synthetic | 0.500 | 0.692 | 0.058 | 0.692 | 0.000 | 0.576 | 142.239 | 497.341 | 9.790 | 54.196 | 36.014 |
| page_routed | synthetic | 0.700 | 0.717 | 0.033 | 0.717 | 0.000 | 0.596 | 215.508 | 753.524 | 4.895 | 44.755 | 50.350 |
| oracle | synthetic | 0.700 | 0.750 |  | 0.750 | 0.000 | 0.614 | 14.557 | 50.899 | 97.552 | 0.000 | 2.448 |
| doc_routed | synthetic | 0.700 | 0.683 | 0.067 | 0.683 | 0.000 | 0.595 | 243.988 | 853.106 | 6.993 | 20.280 | 72.727 |
| random_pages | - | 0.150 | 0.678 |  | 0.678 | 0.000 | 0.557 | 45.568 | 159.327 | 67.599 | 18.648 | 13.753 |
| random_pages | - | 0.300 | 0.672 |  | 0.672 | 0.000 | 0.558 | 90.926 | 317.924 | 56.410 | 15.152 | 28.438 |
| random_pages | - | 0.500 | 0.669 |  | 0.669 | 0.000 | 0.568 | 148.785 | 520.228 | 38.345 | 11.772 | 49.883 |

## Router quality on real pages

| router | auc_gain_medium | spearman_cost_medium | spearman_textgain_medium | auc_gain_heavy | spearman_cost_heavy | spearman_textgain_heavy |
|---|---|---|---|---|---|---|
| real |  | 0.914 |  | 0.781 | 0.924 | 0.276 |
| synthetic |  | -0.522 | -0.078 | 0.858 | 0.186 | 0.230 |

## What each path can find

| path | questions_answered | of | total_seconds |
|---|---|---|---|
| fast | 102 | 120 | 1.000 |
| medium | 99 | 120 | 24.900 |
| heavy | 108 | 120 | 295.900 |

## Worked example 1: pages where heavy reading saved answers (fast missed them)

- **administration_DUDE_692ea5531c3fcf6b5af1b836787b2133.pdf#15** (page 16, text): fast found 0, heavy found 2 of 2; heavy cost 1.28s vs fast 0.0033s; real router predicted gain 0.2. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_692ea5531c3fcf6b5af1b836787b2133.pdf#16"`
- **manual_DUDE_74cf2b3e5d719309e451c07e63fb21e1.pdf#18** (page 19, text): fast found 0, heavy found 2 of 2; heavy cost 2.91s vs fast 0.0233s; real router predicted gain 0.22. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_74cf2b3e5d719309e451c07e63fb21e1.pdf#19"`
- **administration_DUDE_692ea5531c3fcf6b5af1b836787b2133.pdf#13** (page 14, text): fast found 0, heavy found 1 of 2; heavy cost 1.68s vs fast 0.0036s; real router predicted gain 0.2. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_692ea5531c3fcf6b5af1b836787b2133.pdf#14"`
- **manual_DUDE_92e6f39a5879ed34a43417498e72ad27.pdf#16** (page 17, table): fast found 0, heavy found 1 of 1; heavy cost 1.84s vs fast 0.0020s; real router predicted gain 0.0. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_92e6f39a5879ed34a43417498e72ad27.pdf#17"`
- **manual_DUDE_74cf2b3e5d719309e451c07e63fb21e1.pdf#19** (page 20, text): fast found 0, heavy found 1 of 1; heavy cost 2.69s vs fast 0.0081s; real router predicted gain 0.22. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_74cf2b3e5d719309e451c07e63fb21e1.pdf#20"`
- **law_DUDE_f4ae53cfb28429bf8508dc90d812c458.pdf#3** (page 4, text): fast found 0, heavy found 1 of 1; heavy cost 1.78s vs fast 0.0035s; real router predicted gain 0.08. Inspect: `python scripts/real_eval.py --inspect "law_DUDE_f4ae53cfb28429bf8508dc90d812c458.pdf#4"`

## Worked example 2: questions that even heavy-everywhere missed

- academic_DUDE_27f0eaac13c823483721670829682355.pdf p8 (text): *What was the percentage of infants under one year old in St. Pancras who had not been vaccinated according to the vaccination census?*  gold = **29**. Top chunk retrieved: "V majority of these last being children under three months of age.* officer's Befoet- Next, of children over one year but below ten years o£ age, 25,917 were ex". Inspect: `python scripts/real_eval.py --inspect "academic_DUDE_27f0eaac13c823483721670829682355.pdf#8"`
- academic_DUDE_4a80f5ebfc82adb6ee48a4f644c81941.pdf p6 (table): *What is the recommended frequency of blood lead level (BLL) testing for lead-exposed workers with a BLL between 10 and 19 μg/dL?*  gold = **Every 3 months**. Top chunk retrieved: "if repeat BLL measured in 4 weeks remains ≥20 µg/dL, Sowers et al. 2002). Using 1% as a guide, it or if ﬁrst BLL ≥30 µg/dL (see Table 1) can be estimated that n". Inspect: `python scripts/real_eval.py --inspect "academic_DUDE_4a80f5ebfc82adb6ee48a4f644c81941.pdf#6"`
- academic_DUDE_4a80f5ebfc82adb6ee48a4f644c81941.pdf p2 (table): *What is the recommended management for an adult with a blood lead level of 25 $\mu \mathrm{g} / \mathrm{dL}$ if the repeat measurement remains unchanged after 4 weeks?*  gold = **Remove from lead exposure**. Top chunk retrieved: "if repeat BLL measured in 4 weeks remains ≥20 µg/dL, Sowers et al. 2002). Using 1% as a guide, it or if ﬁrst BLL ≥30 µg/dL (see Table 1) can be estimated that n". Inspect: `python scripts/real_eval.py --inspect "academic_DUDE_4a80f5ebfc82adb6ee48a4f644c81941.pdf#2"`
- administration_DUDE_0e22690bb0a737fae78b1f8c6fc0dede.pdf p2 (table): *What is the minimum volume of air to be drawn by the fan according to Regulation 4 of the Wool, Goat-hair and Camel-hair Regulations 1905?*  gold = **35 litres of air per second**. Top chunk retrieved: "off. 0 Regulation 8 Minimum temperature of any draught of 50 F .. 10 degrees Celsius air in each room in which sorting, willowing or combing is carried on. ....". Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_0e22690bb0a737fae78b1f8c6fc0dede.pdf#2"`
- administration_DUDE_51eff2469ca1333116cbe7a45696e13f.pdf p11 (text): *What is the estimated savings over the next 10 years as a result of the new Standard Reinsurance Agreement (SRA) negotiated by the Risk Management Agency (RMA)?*  gold = **$6 billion**. Top chunk retrieved: "any questions. [The prepared statement of Mr. Murphy follows:] PREPARED STATEMENT OF WILLIAM J. ‘‘BILL’’ MURPHY, ADMINISTRATOR, RISK MANAGEMENT AGENCY, U.S. DEP". Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_51eff2469ca1333116cbe7a45696e13f.pdf#11"`
- administration_DUDE_51eff2469ca1333116cbe7a45696e13f.pdf p11 (text): *What percentage of insured acres for the ten major commodities had buy-up coverage in 1999 according to William J. Murphy?*  gold = **73 percent**. Top chunk retrieved: "Wisconsin BLAINE LUETKEMEYER, Missouri KURT SCHRADER, Oregon GLENN THOMPSON, Pennsylvania DEBORAH L. HALVORSON, Illinois BILL CASSIDY, Louisiana KATHLEEN A. DAH". Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_51eff2469ca1333116cbe7a45696e13f.pdf#11"`

## Reading the numbers
- *recall*: share of questions whose answer text was in a retrieved chunk of the right page.
- *regret*: oracle recall minus routed recall at the same spend (0 = perfect choices).
- *router = synthetic* is the router trained only on generated documents; *real* is trained on the real calibration documents.
- *parse_f1_* in pages.csv: overlap of words/numbers between what a path read and the page's ground-truth text.