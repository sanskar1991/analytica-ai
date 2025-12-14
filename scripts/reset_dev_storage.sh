#!/usr/bin/env bash
set -euo pipefail

# Deletes local dev storage directories (safe reset).
# WARNING: removes uploaded/processed data, vector indexes, sqlite db, artifacts.

DATA_DIR="${DATA_DIR:-./data}"
ARTIFACTS_DIR="${ARTIFACTS_DIR:-./artifacts}"
STORAGE_DIR="${STORAGE_DIR:-./storage}"

echo "Resetting dev storage..."
echo "  DATA_DIR      = ${DATA_DIR}"
echo "  ARTIFACTS_DIR = ${ARTIFACTS_DIR}"
echo "  STORAGE_DIR   = ${STORAGE_DIR}"
echo ""

rm -rf "${DATA_DIR}/uploads" "${DATA_DIR}/processed" || true
rm -rf "${ARTIFACTS_DIR}" || true
rm -rf "${STORAGE_DIR}" || true

mkdir -p "${DATA_DIR}/uploads" "${DATA_DIR}/processed" "${DATA_DIR}/samples"
mkdir -p "${ARTIFACTS_DIR}/profiles" "${ARTIFACTS_DIR}/charts" "${ARTIFACTS_DIR}/logs"
mkdir -p "${STORAGE_DIR}/vectordb" "${STORAGE_DIR}/sqlite"

echo "Done. Fresh folders created."
