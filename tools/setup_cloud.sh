#!/usr/bin/env bash
# Create .venv with Playwright, then run the whole test suite on synthetic data.
set -euo pipefail
cd "$(dirname "$0")/.."

[[ -x .venv/bin/python ]] || python3 -m venv .venv
.venv/bin/python -c 'import sys; sys.exit(0 if sys.version_info >= (3, 12) else "Needs Python 3.12 or later")'
.venv/bin/python -m pip install --quiet --only-binary=:all: -r requirements-cloud.txt
# Claude Code cloud sessions already have a matching Chromium here.
[[ -e /opt/pw-browsers/chromium ]] || .venv/bin/python -m playwright install chromium
.venv/bin/python -m unittest discover -s tests
