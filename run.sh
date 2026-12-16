#!/bin/bash
set -eu
cd "$(dirname "$0")"
mkdir -p results
if [ "${1:-}" = "--raw" ]; then
  mkdir -p raw
  python acquire.py
  python registry.py
  python payments.py
  shasum -a 256 -c docs/cms.sha256
  python link.py
fi
python analyze.py
python optimize.py
python tests.py
python tableau.py
python dashboard.py
python verify.py
