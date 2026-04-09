#!/bin/bash
set -e

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"

# Start the FastAPI backend in the background
cd "$ROOT_DIR/backend" && uvicorn main:app --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

# Wait briefly for backend to be ready
sleep 2

# Start Vite frontend (blocks)
cd "$ROOT_DIR/frontend" && npm run dev

# Cleanup on exit
kill $BACKEND_PID 2>/dev/null || true
