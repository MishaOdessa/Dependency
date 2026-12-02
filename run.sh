#!/bin/bash
# Launcher of the dependency graph visualizer.
#   ./run.sh --package NAME --repo URL --version VER [options]
#   ./run.sh            (no arguments) runs the full demo, see tests/demo.sh

ROOT="$(cd "$(dirname "$0")" && pwd)"
export PYTHON=${PYTHON:-python3}

if ! command -v "$PYTHON" > /dev/null 2>&1; then
    echo "Error: '$PYTHON' not found. Install Python 3 or set PYTHON=..." >&2
    exit 1
fi

if [ "$#" -gt 0 ]; then
    exec "$PYTHON" "$ROOT/src/main.py" "$@"
fi
exec bash "$ROOT/tests/demo.sh"
