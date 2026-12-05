#!/usr/bin/env bash
# Rebuild the report: facts -> docx (pass 1) -> pdf -> page numbers -> docx (pass 2) -> pdf -> check.
# usage: bash make.sh <repo_root>
set -e
cd "$(dirname "$0")"
REPO=${1:-../}
SOFFICE="python3 /sessions/amazing-practical-noether/mnt/.claude/skills/docx/scripts/office/soffice.py"; [ -f /sessions/amazing-practical-noether/mnt/.claude/skills/docx/scripts/office/soffice.py ] || SOFFICE=soffice
mkdir -p out
python3 build_facts.py "$REPO" facts.json
node build.js out/report.docx
(cd out && $SOFFICE --headless --convert-to pdf report.docx >/dev/null 2>&1)
python3 paginate.py out/report.pdf out/report.labels.json out/pages.json
node build.js out/report.docx out/pages.json
(cd out && $SOFFICE --headless --convert-to pdf report.docx >/dev/null 2>&1)
python3 paginate.py out/report.pdf out/report.labels.json out/pages_check.json
python3 -c "import json,sys; a=json.load(open('out/pages.json')); b=json.load(open('out/pages_check.json')); d={k:(a[k],b.get(k)) for k in a if a[k]!=b.get(k)}; print('TOC page numbers stable' if not d else 'CHANGED: %s' % d)"
