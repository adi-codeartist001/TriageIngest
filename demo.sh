#!/usr/bin/env bash
# One-click live demo of TriageIngest.  Usage:  bash demo.sh          (run from the repo root)
#   Part A: page-by-page routing of one mixed PDF, fast-only vs routed answers (uses the cached extraction, instant)
#   Part B: ingest a folder with PDF + scan + XLSX + DOCX + PNG + TXT + CSV, then ask questions (LLM answer if .env has a key)
set -e
cd "$(dirname "$0")"
export PYTHONPATH=src:scripts PYTHONWARNINGS=ignore
PY=${PYTHON:-python3}
pause() { if [ -t 0 ]; then read -rp $'\n--- press Enter to continue ---\n'; fi; }

# one-time setup (skipped when already done)
[ -f data/test/cache.pkl ] || { echo "building extraction cache for data/test (one time, ~2-5 min)"; $PY paper/extract_resumable.py test 100000; }
[ -f data/cal/cache.pkl ]  || { echo "building extraction cache for data/cal (one time, ~2-5 min)";  $PY paper/extract_resumable.py cal 100000; }
[ -f router.pkl ] || cp artifacts/router.pkl router.pkl

echo "================ PART A: routing one mixed document (budget 60%) ================"
$PY scripts/demo.py --doc doc2_037.pdf --budget 0.6
pause

echo "================ PART B: ingest a mixed-format folder (budget 100%: the router still keeps pages that gain nothing on the fast path) ================"
$PY scripts/make_demo_docs.py demo_docs
$PY src/rag_ingest.py ingest demo_docs --budget 1.0 --out store
pause

LLM=""
if grep -q "GROQ_API_KEY" .env 2>/dev/null; then LLM="--llm"; fi
ask() { echo; echo ">>> $1"; $PY src/rag_ingest.py query store "$1" -k 3 $LLM; }
ask "What budget (in crore) did the Kulkarni Foundation approve for Project Jal-757?"     # scanned PDF page -> OCR (gold 868.0)
ask "In Table T1391, what is the Savings of Shakunagar?"                                  # scanned table -> recovered table + SQL (gold 9676.2)
ask "What is the Exports of Kalagarh?"                                                    # XLSX sheet -> SQL table store (gold 96.4)
ask "In Table T9001, what is the Coverage of Mehrapur?"                                   # DOCX native table (gold 88.5)
ask "How many thousand beneficiaries did the Bose Commission record under Project Setu-88?"   # PNG image -> OCR (gold 551.3)
ask "What budget (in crore) did the Rao Council approve for Project Harit-12?"            # TXT (gold 245.6)
echo; echo "routing report: store/routing.json"
