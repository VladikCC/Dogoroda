#!/bin/sh
# Offline. Run from repository root with the archived baseline and measurements.
set -eu
R=backend/tests/search_review
AUD=documentations/search-review-2026-12-29
RAW="$HOME/chatgpt/buybye-search-2026-12-29"
P=.venv/bin/python
export PYTHONPATH="backend:$R:${PYTHONPATH:-}" PYTHONDONTWRITEBYTECODE=1 DATABASE_URL=sqlite://
sha256sum --check "$AUD/inputs.sha256"
sha256sum --check "$AUD/holdout.sha256"
"$P" -m unittest discover -s backend/tests
node --check frontend/app.js
"$P" "$R/corpus.py"
"$P" "$R/trace.py"
"$P" "$R/reconcile.py"
if [ "${1:-}" = "--baseline" ]; then
    test -f "$RAW/base/backend/grouping/search.py"
    PYTHONPATH="$RAW/base/backend:$PYTHONPATH" "$P" "$R/compare.py" base
    PYTHONPATH="$RAW/base/backend:$PYTHONPATH" "$P" "$R/modes.py" base
fi
"$P" "$R/compare.py" new
"$P" "$R/compare.py" compare
"$P" "$R/compare.py" enriched
"$P" -c 'from identity import report; report()'
"$P" "$R/ledger.py"
"$P" "$R/coverage.py"
PYTHONPATH="$RAW/base/backend:$PYTHONPATH" "$P" "$R/primary.py" base
"$P" "$R/primary.py" new
"$P" "$R/misses.py"
"$P" "$R/modes.py" new
"$P" "$R/modes.py" report
git diff --check
