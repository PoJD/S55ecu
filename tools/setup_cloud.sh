#!/usr/bin/env bash
# Bootstrap the analyst's environment and verify it using synthetic data.
set -euo pipefail
cd "$(dirname "$0")/.."

case "$*" in
    ""|--with-deps) ;;
    *) echo "Usage: $0 [--with-deps]" >&2; exit 2 ;;
esac

if [[ ! -x .venv/bin/python ]]; then
    python3.12 -m venv .venv
fi
python=.venv/bin/python
"$python" -c 'import sys; sys.exit(0 if sys.version_info[:2] == (3, 12) else "Expected Python 3.12 in .venv")'
"$python" -m pip install --only-binary=:all: -r requirements-cloud.txt
"$python" -m pip check
"$python" -m playwright install "$@" chromium
MPLBACKEND=Agg "$python" - <<'PY'
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.integrate import trapezoid

values = pd.Series(np.arange(3))
if trapezoid(values) != 2:
    raise RuntimeError("Unexpected integration result")
plt.plot(values)
plt.gcf().canvas.draw()
PY
"$python" -m unittest discover -s tests -v
PYTHONPATH=. "$python" tests/playwright_offline.py
