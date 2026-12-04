# TriageIngest paper, IEEE format

`TriageIngest_IEEE.pdf` is the research paper in the official IEEE conference template (IEEEtran). It has 13 pages, 8 figures, 14 tables, 4 equations and 24 references. Each reference ends with a clickable "[Online]. Available:" DOI or arXiv link.

Its structure follows the reference paper the team chose (`IEEE_Research_Paper_Final.pdf`):

| Section | Contents |
|---|---|
| I. Introduction | A. Background and key concepts, B. why one parser is not enough, C. the main research question and RQ1–RQ6, D. objectives and contributions, then a roadmap |
| II. Related Work | One paragraph per paper (what they did, what they found, what we add, where theirs is stronger), plus Table I |
| III. Research Gap and Motivation | Four gaps, each linked to the RQs |
| IV. Methodology | Framework figure, settings table, dataset, leakage control, problem, paths, profiler, router, planner, index, metric |
| V. Results | One subsection per RQ, each ending with "Comparison with prior work"; V-L is the comparative table (dimensions A–G) |
| VI. Discussion | Observation / interpretation pairs, then implications for real use |
| VII–VIII | Bulleted limitations; a conclusion that answers each RQ |

`TriageIngest_IEEE_overleaf.zip` compiles as is on Overleaf (pdfLaTeX + BibTeX).

## Rebuild

```bash
sh paper/ieee/build.sh
```

This writes the numbers, the bibliography (`scripts/make_bib.py` converts `../acl/refs.bib`), the figures and the PDF. The paper shares its numbers, scripts and analyses with the ACL version in `../acl/` (see `../acl/README.md`), so never type a number by hand: use `\V{key}` from `numbers.tex`. IEEEtran.cls (v1.8b) and IEEEtran.bst (v1.14) are the official CTAN files.
