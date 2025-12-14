#!/usr/bin/env bash
set -euo pipefail

# Run FastAPI in dev mode (expects app/main.py later)
export PYTHONUNBUFFERED=1

if [[ -f ".env" ]]; then
  # shellcheck disable=SC2046
  export $(grep -v '^#' .env | xargs) || true
fi

HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8000}"

echo "Starting API at http://${HOST}:${PORT}"
exec uvicorn app.main:app --host "$HOST" --port "$PORT" --reload
