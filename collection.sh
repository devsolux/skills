#!/bin/bash
# Works with macOS Bash 3.2 and Linux. Uses an existing ALP Python environment.
set -euo pipefail

ROOT="$(CDPATH='' cd "$(dirname "$0")" && pwd -P)"
ALP_CHECKOUT="${ALP_REPO:-$ROOT/../../DevRust/alp}"
if [[ -n "${ALP_PYTHON:-}" ]]; then
  PYTHON_BIN="$ALP_PYTHON"
elif [[ -n "${PYTHON:-}" ]]; then
  PYTHON_BIN="$PYTHON"
elif [[ -x "$ALP_CHECKOUT/.venv/bin/python" ]]; then
  PYTHON_BIN="$ALP_CHECKOUT/.venv/bin/python"
else
  PYTHON_BIN="python3"
fi

export PYTHONDONTWRITEBYTECODE=1
export PYTHONUTF8=1
export LANGUAGE=en
exec "$PYTHON_BIN" -B "$ROOT/tools/collection.py" --root "$ROOT" "$@"
