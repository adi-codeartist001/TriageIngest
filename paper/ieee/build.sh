#!/bin/sh
# Rebuild numbers, bibliography, figures and the IEEE PDF. Run from the repository root:  sh paper/ieee/build.sh
set -e
python paper/acl/scripts/make_numbers.py          # writes numbers.tex and examples.tex for both paper/acl and paper/ieee
python paper/ieee/scripts/make_bib.py             # refs.bib for IEEE style, from paper/acl/refs.bib
FIG_COL=3.45 FIG_FULL=7.0 FIG_OUT=paper/ieee/figures python paper/acl/scripts/figures_acl.py
cd paper/ieee
pdflatex -interaction=nonstopmode TriageIngest_IEEE.tex >/dev/null
bibtex TriageIngest_IEEE >/dev/null
pdflatex -interaction=nonstopmode TriageIngest_IEEE.tex >/dev/null
pdflatex -interaction=nonstopmode TriageIngest_IEEE.tex | grep -E "^!|Output written" || true
