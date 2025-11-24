#!/bin/bash
# Helper script to run static frontend via http-server

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/webapp"

if [ ! -f "index.html" ]; then
    echo "[error] index.html not found. Run the script from the project root."
    exit 1
fi

if [ ! -d "node_modules" ]; then
    echo "[deps] Installing npm dependencies..."
    npm install
fi

FRONTEND_PORT=${FRONTEND_PORT:-3000}
BACKEND_PORT=${BACKEND_PORT:-9100}

echo "[run] Frontend: http://localhost:$FRONTEND_PORT"
echo "[hint] Backend should run at http://localhost:$BACKEND_PORT"

npm start
