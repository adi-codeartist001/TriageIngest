#!/bin/sh
# Rebuild numbers, figures and the PDF. Run from the repository root:  sh paper/acl/build.sh
set -e
python paper/acl/scripts/make_numbers.py
python paper/acl/scripts/figures_acl.py
cd paper/acl
pdflatex -interaction=nonstopmode TriageIngest_ACL.tex >/dev/null
bibtex TriageIngest_ACL >/dev/null
pdflatex -interaction=nonstopmode TriageIngest_ACL.tex >/dev/null
pdflatex -interaction=nonstopmode TriageIngest_ACL.tex | grep -E "^!|Output written" || true
