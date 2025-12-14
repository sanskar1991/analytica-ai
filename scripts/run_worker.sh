#!/usr/bin/env bash
set -euo pipefail

# Placeholder worker runner (useful later for async profiling/indexing).
# For now, it just prints a message and exits.
# When we implement a worker, we can switch this to:
#   python -m app.worker

if [[ -f ".env" ]]; then
  # shellcheck disable=SC2046
  export $(grep -v '^#' .env | xargs) || true
fi

echo "No background worker implemented yet."
echo "Later this will run ingestion/profiling/indexing jobs asynchronously."
exit 0
