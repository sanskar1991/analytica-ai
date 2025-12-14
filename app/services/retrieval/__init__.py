"""
Retrieval layer:

- Builds embeddings for metadata text (schema summaries, column meanings, etc.)
- Stores embeddings in a local vector store (Chroma default, FAISS optional)
- Retrieves relevant context for a user question

This is "RAG for metadata" (not for full dataset rows).
"""
