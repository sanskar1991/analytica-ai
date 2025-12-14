#!/usr/bin/env bash
set -euo pipefail

# Downloads free local models for Ollama.
# Usage:
#   ./scripts/download_models.sh
#   OLLAMA_MODEL="qwen2.5:7b" ./scripts/download_models.sh

if ! command -v ollama >/dev/null 2>&1; then
  echo "Error: 'ollama' not found. Install Ollama first."
  exit 1
fi

MODEL="${OLLAMA_MODEL:-llama3.1:8b}"
EMBED_MODEL_HINT="${EMBEDDING_MODEL:-sentence-transformers/all-MiniLM-L6-v2}"

echo "Pulling Ollama LLM model: ${MODEL}"
ollama pull "${MODEL}"

echo ""
echo "Embedding model (sentence-transformers) will be downloaded automatically by Python on first run:"
echo "  ${EMBED_MODEL_HINT}"
echo ""
echo "Done."
