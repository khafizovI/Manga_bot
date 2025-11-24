#!/bin/bash
# Helper script to launch FastAPI backend and Telegram bot together

set -e

echo "[run] Launching backend and bot..."
cd "$(dirname "$0")"

# Detect virtual environment directory (supports venv and .venv on Linux/Windows)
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

# Ensure Python deps are available
if ! python -m pip show fastapi >/dev/null 2>&1; then
    echo "[deps] Installing requirements..."
    python -m pip install -r requirements.txt
fi

# Choose backend port (9100 avoids common Windows port reservations)
BACKEND_PORT=${BACKEND_PORT:-9100}
export BACKEND_URL=${BACKEND_URL:-http://localhost:$BACKEND_PORT}

# Launch backend
echo "[run] Starting FastAPI backend on port $BACKEND_PORT..."
uvicorn backend.main:app --host 0.0.0.0 --port "$BACKEND_PORT" --reload > backend.log 2>&1 &
BACKEND_PID=$!
echo "[ok] Backend PID: $BACKEND_PID"

sleep 3

# Launch bot
echo "[run] Starting Telegram bot..."
python bot.py > bot.log 2>&1 &
BOT_PID=$!
echo "[ok] Bot PID: $BOT_PID"

echo ""
echo "[info] Backend URL: $BACKEND_URL"
echo "[log] tail -f backend.log bot.log"
echo ""
echo "[hint] Close this terminal or press Ctrl+C to stop tailing logs (processes keep running)."

# Stream logs in this terminal; backend/bot keep running after exit
tail -n 50 -f backend.log bot.log
