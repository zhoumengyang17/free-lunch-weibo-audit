#!/usr/bin/env bash
# Regenerate examples/evidence_sheet_demo.json output (synthetic data only).
set -euo pipefail
cd "$(dirname "$0")/.."
python free-lunch-weibo-audit/scripts/evidence_sheet.py examples/evidence_sheet_demo.json