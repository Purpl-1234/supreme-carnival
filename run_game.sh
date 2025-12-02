#!/usr/bin/env bash
# Simple launcher for Mystical Adventures
# Usage: ./run_game.sh [gui|cli]

set -euo pipefail
MODE=${1:-gui}

# Prefer workspace virtualenv if present
VENV_PY=".venv/bin/python"
if [ -x "$VENV_PY" ]; then
  PY="$VENV_PY"
else
  PY=$(command -v python3 || command -v python)
fi

case "$MODE" in
  gui)
    echo "Launching GUI..."
    $PY adventure_game_gui.py
    ;;
  cli)
    echo "Launching CLI..."
    $PY adventure_game.py
    ;;
  *)
    echo "Usage: $0 [gui|cli]"
    exit 1
    ;;
esac
