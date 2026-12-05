# Real-document run: real2

Calibration: 249 pages, 139 questions. Test: 286 pages, 120 questions. 58 test pages have no text layer.

## Setups (all numbers on the test documents)

| setup | router | budget | recall | regret_vs_oracle | chunk_recall | sql_hit | mrr10 | sec | sec_per_1k_pages | pct_fast | pct_medium | pct_heavy |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fast_everywhere | - |  | 0.692 |  | 0.692 | 0.000 | 0.579 | 0.528 | 1.847 | 100.000 | 0.000 | 0.000 |
| medium_everywhere | - |  | 0.708 |  | 0.708 | 0.000 | 0.577 | 24.957 | 87.263 | 0.000 | 100.000 | 0.000 |
| heavy_everywhere | - |  | 0.742 |  | 0.742 | 0.000 | 0.644 | 289.597 | 1012.577 | 0.000 | 0.000 | 100.000 |
| doc_rule | - |  | 0.750 |  | 0.750 | 0.000 | 0.659 | 276.156 | 965.579 | 34.965 | 0.000 | 65.035 |
| page_routed | real | 0.050 | 0.692 | 0.083 | 0.692 | 0.000 | 0.579 | 19.489 | 68.145 | 95.455 | 0.000 | 4.545 |
| oracle | real | 0.050 | 0.775 |  | 0.775 | 0.000 | 0.647 | 13.978 | 48.873 | 97.203 | 0.000 | 2.797 |
| doc_routed | real | 0.050 | 0.675 | 0.100 | 0.675 | 0.000 | 0.576 | 25.602 | 89.517 | 92.308 | 0.000 | 7.692 |
| page_routed | real | 0.150 | 0.717 | 0.058 | 0.717 | 0.000 | 0.601 | 52.888 | 184.923 | 89.510 | 0.000 | 10.490 |
| oracle | real | 0.150 | 0.775 |  | 0.775 | 0.000 | 0.647 | 13.978 | 48.873 | 97.203 | 0.000 | 2.797 |
| doc_routed | real | 0.150 | 0.708 | 0.067 | 0.708 | 0.000 | 0.593 | 51.546 | 180.230 | 86.713 | 0.000 | 13.287 |
| page_routed | real | 0.300 | 0.733 | 0.042 | 0.733 | 0.000 | 0.636 | 101.761 | 355.807 | 80.769 | 0.000 | 19.231 |
| oracle | real | 0.300 | 0.775 |  | 0.775 | 0.000 | 0.647 | 13.978 | 48.873 | 97.203 | 0.000 | 2.797 |
| doc_routed | real | 0.300 | 0.742 | 0.033 | 0.742 | 0.000 | 0.631 | 110.193 | 385.289 | 70.629 | 0.000 | 29.371 |
| page_routed | real | 0.500 | 0.733 | 0.042 | 0.733 | 0.000 | 0.621 | 119.424 | 417.566 | 77.622 | 0.000 | 22.378 |
| oracle | real | 0.500 | 0.775 |  | 0.775 | 0.000 | 0.647 | 13.978 | 48.873 | 97.203 | 0.000 | 2.797 |
| doc_routed | real | 0.500 | 0.742 | 0.033 | 0.742 | 0.000 | 0.615 | 154.112 | 538.855 | 55.594 | 0.000 | 44.406 |
| page_routed | real | 0.700 | 0.733 | 0.042 | 0.733 | 0.000 | 0.621 | 119.424 | 417.566 | 77.622 | 0.000 | 22.378 |
| oracle | real | 0.700 | 0.775 |  | 0.775 | 0.000 | 0.647 | 13.978 | 48.873 | 97.203 | 0.000 | 2.797 |
| doc_routed | real | 0.700 | 0.775 | 0.000 | 0.775 | 0.000 | 0.660 | 196.939 | 688.597 | 41.608 | 0.000 | 58.392 |
| page_routed | synthetic | 0.050 | 0.683 | 0.092 | 0.683 | 0.000 | 0.557 | 21.788 | 76.183 | 58.042 | 41.958 | 0.000 |
| oracle | synthetic | 0.050 | 0.775 |  | 0.775 | 0.000 | 0.647 | 13.978 | 48.873 | 97.203 | 0.000 | 2.797 |
| doc_routed | synthetic | 0.050 | 0.658 | 0.117 | 0.658 | 0.000 | 0.549 | 17.612 | 61.579 | 68.182 | 31.818 | 0.000 |
| page_routed | synthetic | 0.150 | 0.683 | 0.092 | 0.683 | 0.000 | 0.564 | 44.491 | 155.564 | 33.916 | 59.091 | 6.993 |
| oracle | synthetic | 0.150 | 0.775 |  | 0.775 | 0.000 | 0.647 | 13.978 | 48.873 | 97.203 | 0.000 | 2.797 |
| doc_routed | synthetic | 0.150 | 0.675 | 0.100 | 0.675 | 0.000 | 0.556 | 45.572 | 159.343 | 36.713 | 62.238 | 1.049 |
| page_routed | synthetic | 0.300 | 0.683 | 0.092 | 0.683 | 0.000 | 0.579 | 105.233 | 367.948 | 23.776 | 54.196 | 22.028 |
| oracle | synthetic | 0.300 | 0.775 |  | 0.775 | 0.000 | 0.647 | 13.978 | 48.873 | 97.203 | 0.000 | 2.797 |
| doc_routed | synthetic | 0.300 | 0.692 | 0.083 | 0.692 | 0.000 | 0.590 | 90.353 | 315.920 | 15.734 | 72.378 | 11.888 |
| page_routed | synthetic | 0.500 | 0.700 | 0.075 | 0.700 | 0.000 | 0.601 | 152.557 | 533.415 | 14.685 | 46.154 | 39.161 |
| oracle | synthetic | 0.500 | 0.775 |  | 0.775 | 0.000 | 0.647 | 13.978 | 48.873 | 97.203 | 0.000 | 2.797 |
| doc_routed | synthetic | 0.500 | 0.717 | 0.058 | 0.717 | 0.000 | 0.615 | 138.179 | 483.145 | 9.441 | 59.790 | 30.769 |
| page_routed | synthetic | 0.700 | 0.742 | 0.033 | 0.742 | 0.000 | 0.626 | 206.902 | 723.433 | 5.944 | 44.406 | 49.650 |
| oracle | synthetic | 0.700 | 0.775 |  | 0.775 | 0.000 | 0.647 | 13.978 | 48.873 | 97.203 | 0.000 | 2.797 |
| doc_routed | synthetic | 0.700 | 0.725 | 0.050 | 0.725 | 0.000 | 0.628 | 243.252 | 850.532 | 6.993 | 25.874 | 67.133 |
| random_pages | - | 0.150 | 0.694 |  | 0.694 | 0.000 | 0.579 | 42.565 | 148.830 | 67.599 | 19.347 | 13.054 |
| random_pages | - | 0.300 | 0.703 |  | 0.703 | 0.000 | 0.587 | 83.571 | 292.206 | 58.625 | 15.385 | 25.991 |
| random_pages | - | 0.500 | 0.719 |  | 0.719 | 0.000 | 0.599 | 137.724 | 481.552 | 41.725 | 11.422 | 46.853 |

## Router quality on real pages

| router | auc_gain_medium | spearman_cost_medium | spearman_textgain_medium | auc_gain_heavy | spearman_cost_heavy | spearman_textgain_heavy |
|---|---|---|---|---|---|---|
| real |  | 0.913 |  | 0.779 | 0.930 | 0.282 |
| synthetic |  | -0.521 | -0.078 | 0.851 | 0.175 | 0.236 |

## What each path can find

| path | questions_answered | of | total_seconds |
|---|---|---|---|
| fast | 102 | 120 | 0.500 |
| medium | 99 | 120 | 25.000 |
| heavy | 110 | 120 | 289.600 |

## Worked example 1: pages where heavy reading saved answers (fast missed them)

- **administration_DUDE_692ea5531c3fcf6b5af1b836787b2133.pdf#15** (page 16, text): fast found 0, heavy found 2 of 2; heavy cost 1.04s vs fast 0.0002s; real router predicted gain 0.2. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_692ea5531c3fcf6b5af1b836787b2133.pdf#16"`
- **administration_DUDE_692ea5531c3fcf6b5af1b836787b2133.pdf#13** (page 14, text): fast found 0, heavy found 2 of 2; heavy cost 1.56s vs fast 0.0002s; real router predicted gain 0.2. Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_692ea5531c3fcf6b5af1b836787b2133.pdf#14"`
- **manual_DUDE_74cf2b3e5d719309e451c07e63fb21e1.pdf#18** (page 19, text): fast found 0, heavy found 2 of 2; heavy cost 2.50s vs fast 0.0001s; real router predicted gain 0.22. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_74cf2b3e5d719309e451c07e63fb21e1.pdf#19"`
- **manual_DUDE_92e6f39a5879ed34a43417498e72ad27.pdf#16** (page 17, table): fast found 0, heavy found 1 of 1; heavy cost 1.84s vs fast 0.0020s; real router predicted gain 0.0. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_92e6f39a5879ed34a43417498e72ad27.pdf#17"`
- **manual_DUDE_74cf2b3e5d719309e451c07e63fb21e1.pdf#19** (page 20, text): fast found 0, heavy found 1 of 1; heavy cost 2.31s vs fast 0.0002s; real router predicted gain 0.22. Inspect: `python scripts/real_eval.py --inspect "manual_DUDE_74cf2b3e5d719309e451c07e63fb21e1.pdf#20"`
- **law_DUDE_f4ae53cfb28429bf8508dc90d812c458.pdf#3** (page 4, text): fast found 0, heavy found 1 of 1; heavy cost 1.52s vs fast 0.0002s; real router predicted gain 0.08. Inspect: `python scripts/real_eval.py --inspect "law_DUDE_f4ae53cfb28429bf8508dc90d812c458.pdf#4"`

## Worked example 2: questions that even heavy-everywhere missed

- academic_DUDE_27f0eaac13c823483721670829682355.pdf p8 (text): *What was the percentage of infants under one year old in St. Pancras who had not been vaccinated according to the vaccination census?*  gold = **29**. Top chunk retrieved: "EXTRACTS f^Sa^j fmt^&ffi- FROM THE ANNUAL REPORT OF | V majority of these last being children under three months of age.* officer's Befoet- Next, of children ov". Inspect: `python scripts/real_eval.py --inspect "academic_DUDE_27f0eaac13c823483721670829682355.pdf#8"`
- academic_DUDE_4a80f5ebfc82adb6ee48a4f644c81941.pdf p6 (table): *What is the recommended frequency of blood lead level (BLL) testing for lead-exposed workers with a BLL between 10 and 19 μg/dL?*  gold = **Every 3 months**. Top chunk retrieved: "of Health Services, Occupational Health Branch, Richmond, California, Kosnett et al. on its website (OSHA 2005). | if repeat BLL measured in 4 weeks remains ≥20". Inspect: `python scripts/real_eval.py --inspect "academic_DUDE_4a80f5ebfc82adb6ee48a4f644c81941.pdf#6"`
- administration_DUDE_0e22690bb0a737fae78b1f8c6fc0dede.pdf p2 (table): *What is the minimum volume of air to be drawn by the fan according to Regulation 4 of the Wool, Goat-hair and Camel-hair Regulations 1905?*  gold = **35 litres of air per second**. Top chunk retrieved: "1680 Health and Safety No. 438 1980 No. SCHEDuLE Regulation 2 <: '=> Amendments to Regulations | off. 0 Regulation 8 Minimum temperature of any draught of 50 F ". Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_0e22690bb0a737fae78b1f8c6fc0dede.pdf#2"`
- administration_DUDE_51eff2469ca1333116cbe7a45696e13f.pdf p11 (text): *What is the estimated savings over the next 10 years as a result of the new Standard Reinsurance Agreement (SRA) negotiated by the Risk Management Agency (RMA)?*  gold = **$6 billion**. Top chunk retrieved: "HEARING TO REVIEW THE STATE OF THE CROP 8 type of excess windfalls experienced during the | any questions. [The prepared statement of Mr. Murphy follows:] PREPA". Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_51eff2469ca1333116cbe7a45696e13f.pdf#11"`
- administration_DUDE_51eff2469ca1333116cbe7a45696e13f.pdf p11 (text): *What percentage of insured acres for the ten major commodities had buy-up coverage in 1999 according to William J. Murphy?*  gold = **73 percent**. Top chunk retrieved: "HEARING TO REVIEW THE STATE OF THE CROP | 7 not simply transfer a greater share of the riskier policies to the companies, while allowing the companies to retain". Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_51eff2469ca1333116cbe7a45696e13f.pdf#11"`
- administration_DUDE_9b4c030cdb0b1495ad88275bb936a5dc.pdf p1 (text): *On which date did the British Tanker Co. Ltd. submit the application for the certificate of approval of the position of the centre of the disc and the lines to be used in connection with it?*  gold = **13th day of June 1932**. Top chunk retrieved: "REPORT OF THE DIRECTORS & Management Discussion and ANNEXURE TO THE REPORT OF THE DIRECTORS FOR | Plc. Anand N. 48 Div. Chief Exec. (HD) 41,14,273 17,23,927 B.A". Inspect: `python scripts/real_eval.py --inspect "administration_DUDE_9b4c030cdb0b1495ad88275bb936a5dc.pdf#1"`

## Reading the numbers
- *recall*: share of questions whose answer text was in a retrieved chunk of the right page.
- *regret*: oracle recall minus routed recall at the same spend (0 = perfect choices).
- *router = synthetic* is the router trained only on generated documents; *real* is trained on the real calibration documents.
- *parse_f1_* in pages.csv: overlap of words/numbers between what a path read and the page's ground-truth text.