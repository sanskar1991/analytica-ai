# Storage (Local Dev)

This directory contains **local, non-production persistence**.

## vectordb/
- Stores vector indexes for metadata and text embeddings
- Backed by Chroma or FAISS (configurable)
- Rebuilt safely during development

## sqlite/
- SQLite database for:
  - dataset registry
  - inferred schema & metadata
  - chat history (later)
- Used only in dev mode
- Can be reset safely using:
  scripts/reset_dev_storage.sh

⚠️ Do NOT commit actual data or DB files to Git.
