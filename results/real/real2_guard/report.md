# Real-document run: real2

Calibration: 249 pages, 139 questions. Test: 286 pages, 120 questions. 58 test pages have no text layer.

## Setups (all numbers on the test documents)

| setup | router | budget | recall | regret_vs_oracle | chunk_recall | sql_hit | mrr10 | sec | sec_per_1k_pages | pct_fast | pct_medium | pct_heavy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fast_everywhere | - |  | 0.667 |  | 0.667 | 0.000 | 0.549 | 0.539 | 1.885 | 100.000 | 0.000 | 0.000 |
| medium_everywhere | - |  | 0.692 |  | 0.692 | 0.000 | 0.564 | 25.464 | 89.036 | 0.000 | 100.000 | 0.000 |
| heavy_everywhere | - |  | 0.717 |  | 0.717 | 0.000 | 0.618 | 292.298 | 1022.022 | 0.000 | 0.000 | 100.000 |
| doc_rule | - |  | 0.733 |  | 0.733 | 0.000 | 0.645 | 278.613 | 974.170 | 34.965 | 0.000 | 65.035 |
| page_routed | real | 0.050 | 0.667 | 0.100 | 0.667 | 0.000 | 0.550 | 19.500 | 68.183 | 95.455 | 0.000 | 4.545 |
| oracle | real | 0.050 | 0.767 |  | 0.767 | 0.000 | 0.618 | 13.989 | 48.911 | 97.203 | 0.000 | 2.797 |
| doc_routed | real | 0.050 | 0.650 | 0.117 | 0.650 | 0.000 | 0.532 | 25.754 | 90.048 | 92.308 | 0.000 | 7.692 |
| page_routed | real | 0.150 | 0.700 | 0.067 | 0.700 | 0.000 | 0.595 | 52.899 | 184.961 | 89.510 | 0.000 | 10.490 |
| oracle | real | 0.150 | 0.767 |  | 0.767 | 0.000 | 0.618 | 13.989 | 48.911 | 97.203 | 0.000 | 2.797 |
| doc_routed | real | 0.150 | 0.692 | 0.075 | 0.692 | 0.000 | 0.574 | 51.698 | 180.762 | 86.713 | 0.000 | 13.287 |
| page_routed | real | 0.300 | 0.717 | 0.050 | 0.717 | 0.000 | 0.615 | 102.871 | 359.689 | 80.420 | 0.000 | 19.580 |
| oracle | real | 0.300 | 0.767 |  | 0.767 | 0.000 | 0.618 | 13.989 | 48.911 | 97.203 | 0.000 | 2.797 |
| doc_routed | real | 0.300 | 0.725 | 0.042 | 0.725 | 0.000 | 0.608 | 110.345 | 385.820 | 70.629 | 0.000 | 29.371 |
| page_routed | real | 0.500 | 0.717 | 0.050 | 0.717 | 0.000 | 0.604 | 119.948 | 419.398 | 77.622 | 0.000 | 22.378 |
| oracle | real | 0.500 | 0.767 |  | 0.767 | 0.000 | 0.618 | 13.989 | 48.911 | 97.203 | 0.000 | 2.797 |
| doc_routed | real | 0.500 | 0.725 | 0.042 | 0.725 | 0.000 | 0.593 | 154.325 | 539.599 | 55.594 | 0.000 | 44.406 |
| page_routed | real | 0.700 | 0.717 | 0.050 | 0.717 | 0.000 | 0.604 | 119.948 | 419.398 | 77.622 | 0.000 | 22.378 |
| oracle | real | 0.700 | 0.767 |  | 0.767 | 0.000 | 0.618 | 13.989 | 48.911 | 97.203 | 0.000 | 2.797 |
| doc_routed | real | 0.700 | 0.767 | 0.000 | 0.767 | 0.000 | 0.621 | 197.151 | 689.341 | 41.608 | 0.000 | 58.392 |
| page_routed | synthetic | 0.050 | 0.675 | 0.092 | 0.675 | 0.000 | 0.550 | 22.151 | 77.451 | 58.042 | 41.608 | 0.350 |
| oracle | synthetic | 0.050 | 0.767 |  | 0.767 | 0.000 | 0.618 | 13.989 | 48.911 | 97.203 | 0.000 | 2.797 |
| doc_routed | synthetic | 0.050 | 0.625 | 0.142 | 0.625 | 0.000 | 0.529 | 24.926 | 87.155 | 68.182 | 31.469 | 0.350 |
| page_routed | synthetic | 0.150 | 0.683 | 0.083 | 0.683 | 0.000 | 0.553 | 44.822 | 156.720 | 33.916 | 58.042 | 8.042 |
| oracle | synthetic | 0.150 | 0.767 |  | 0.767 | 0.000 | 0.618 | 13.989 | 48.911 | 97.203 | 0.000 | 2.797 |
| doc_routed | synthetic | 0.150 | 0.650 | 0.117 | 0.650 | 0.000 | 0.538 | 46.055 | 161.031 | 36.713 | 61.189 | 2.098 |
| page_routed | synthetic | 0.300 | 0.675 | 0.092 | 0.675 | 0.000 | 0.541 | 113.648 | 397.369 | 23.776 | 52.797 | 23.427 |
| oracle | synthetic | 0.300 | 0.767 |  | 0.767 | 0.000 | 0.618 | 13.989 | 48.911 | 97.203 | 0.000 | 2.797 |
| doc_routed | synthetic | 0.300 | 0.683 | 0.083 | 0.683 | 0.000 | 0.555 | 96.654 | 337.951 | 15.734 | 70.979 | 13.287 |
| page_routed | synthetic | 0.500 | 0.692 | 0.075 | 0.692 | 0.000 | 0.565 | 154.660 | 540.769 | 14.336 | 45.455 | 40.210 |
| oracle | synthetic | 0.500 | 0.767 |  | 0.767 | 0.000 | 0.618 | 13.989 | 48.911 | 97.203 | 0.000 | 2.797 |
| doc_routed | synthetic | 0.500 | 0.692 | 0.075 | 0.692 | 0.000 | 0.559 | 141.853 | 495.991 | 9.790 | 55.594 | 34.615 |
| page_routed | synthetic | 0.700 | 0.725 | 0.042 | 0.725 | 0.000 | 0.598 | 209.731 | 733.325 | 5.594 | 45.105 | 49.301 |
| oracle | synthetic | 0.700 | 0.767 |  | 0.767 | 0.000 | 0.618 | 13.989 | 48.911 | 97.203 | 0.000 | 2.797 |
| doc_routed | synthetic | 0.700 | 0.700 | 0.067 | 0.700 | 0.000 | 0.596 | 246.148 | 860.656 | 6.993 | 20.280 | 72.727 |
| random_pages | - | 0.150 | 0.672 |  | 0.672 | 0.000 | 0.557 | 43.981 | 153.780 | 67.249 | 19.347 | 13.403 |
| random_pages | - | 0.300 | 0.672 |  | 0.672 | 0.000 | 0.563 | 86.560 | 302.658 | 56.061 | 16.317 | 27.622 |
| random_pages | - | 0.500 | 0.689 |  | 0.689 | 0.000 | 0.569 | 141.615 | 495.156 | 39.627 | 12.005 | 48.368 |

## Router quality on real pages

| router | auc_gain_medium | spearman_cost_medium | spearman_textgain_medium | auc_gain_heavy | spearman_cost_heavy | spearman_textgain_heavy |
|---|---|---|---|---|---|---|
| real |  | 0.914 |  | 0.779 | 0.930 | 0.280 |
| synthetic |  | -0.515 | -0.073 | 0.851 | 0.173 | 0.228 |

## What each path can find

| path | questions_answered | of | total_seconds |
|---|---|---|---|
| fast | 102 | 120 | 0.500 |
| medium | 99 | 120 | 25.500 |
| heavy | 110 | 120 | 292.300 |

## Worked example 1: pages where heavy reading saved answers (fast missed them)

- **administration_DUDE_692ea5531c3fcf6b5af1b836787b2133.pdf#15** (page 16, text): fast found 0, heavy found 2 of 2; heavy cost 1.04s vs fast 0.0002s; real router predicted gain 0.2. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_692ea5531c3fcf6b5af1b836787b2133.pdf#16"`
- **administration_DUDE_692ea5531c3fcf6b5af1b836787b2133.pdf#13** (page 14, text): fast found 0, heavy found 2 of 2; heavy cost 1.56s vs fast 0.0002s; real router predicted gain 0.2. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_692ea5531c3fcf6b5af1b836787b2133.pdf#14"`
- **manual_DUDE_74cf2b3e5d719309e451c07e63fb21e1.pdf#18** (page 19, text): fast found 0, heavy found 2 of 2; heavy cost 2.50s vs fast 0.0001s; real router predicted gain 0.22. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_74cf2b3e5d719309e451c07e63fb21e1.pdf#19"`
- **manual_DUDE_92e6f39a5879ed34a43417498e72ad27.pdf#16** (page 17, table): fast found 0, heavy found 1 of 1; heavy cost 1.84s vs fast 0.0020s; real router predicted gain 0.0. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_92e6f39a5879ed34a43417498e72ad27.pdf#17"`
- **manual_DUDE_74cf2b3e5d719309e451c07e63fb21e1.pdf#19** (page 20, text): fast found 0, heavy found 1 of 1; heavy cost 2.31s vs fast 0.0002s; real router predicted gain 0.22. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_74cf2b3e5d719309e451c07e63fb21e1.pdf#20"`
- **law_DUDE_f4ae53cfb28429bf8508dc90d812c458.pdf#3** (page 4, text): fast found 0, heavy found 1 of 1; heavy cost 1.52s vs fast 0.0002s; real router predicted gain 0.08. Inspect: `python scripts/real_eval.py --inspect "law_DUDE_f4ae53cfb28429bf8508dc90d812c458.pdf#4"`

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