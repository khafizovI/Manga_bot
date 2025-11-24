#!/bin/bash
# Helper script to run only the FastAPI backend locally

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [ -d "./venv" ]; then
    VENV_DIR="./venv"
elif [ -d "./.venv" ]; then
    VENV_DIR="./.venv"
else
    echo "[error] Virtual environment not found. Create it via: python -m venv venv"
    exit 1
fi

if [ -f "$VENV_DIR/bin/activate" ]; then
    # shellcheck disable=SC1091
    source "$VENV_DIR/bin/activate"
elif [ -f "$VENV_DIR/Scripts/activate" ]; then
    # shellcheck disable=SC1091
    source "$VENV_DIR/Scripts/activate"
else
    echo "[error] Cannot find activate script in $VENV_DIR"
    exit 1
fi

if [ ! -f "backend/main.py" ]; then
    echo "[error] backend/main.py not found. Run the script from the project root."
    exit 1
fi

if ! python -m pip show fastapi >/dev/null 2>&1; then
    echo "[deps] Installing requirements..."
    python -m pip install -r requirements.txt
fi

BACKEND_PORT=${BACKEND_PORT:-9100}
echo "[run] Backend port: $BACKEND_PORT"
uvicorn backend.main:app --host 0.0.0.0 --port "$BACKEND_PORT" --reload
