#!/usr/bin/env bash
# Rebuild everything from the committed raw snapshot. Add --refresh to re-download Samadhaan first.
set -euo pipefail
cd "$(dirname "$0")"
PY=${PYTHON:-python3}
[[ "${1:-}" == "--refresh" ]] && $PY src/fetch_samadhaan.py
$PY src/parse_samadhaan.py
$PY src/analyze.py
$PY src/run_sql.py
$PY src/build_site.py
