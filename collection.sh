#!/bin/bash
# Compatible with macOS /bin/bash 3.2 (including Apple Silicon) and Linux Bash.
# Offline by default. No package installation, network access or skill execution.
set -euo pipefail

ROOT="$(CDPATH='' cd "$(dirname "$0")" && pwd -P)"
PYTHON_BIN="${PYTHON:-python3}"
export PYTHONDONTWRITEBYTECODE=1
export PYTHONUTF8=1

if ! command -v "$PYTHON_BIN" >/dev/null 2>&1; then
  printf '%s\n' 'Python 3.10+ is required. Set PYTHON to an installed interpreter path.' >&2
  exit 127
fi

exec "$PYTHON_BIN" -B "$ROOT/tools/collection.py" --root "$ROOT" "$@"
