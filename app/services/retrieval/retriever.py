from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.services.retrieval.embedder import Embedder
from app.services.retrieval.vector_store import RetrievedDoc, VectorStore


@dataclass(frozen=True)
class RetrievalResult:
    context_text: str
    docs: list[RetrievedDoc]


class Retriever:
    """
    High-level RAG retrieval for metadata.
    """

    def __init__(self) -> None:
        self.embedder = Embedder()
        self.store = VectorStore()

    def retrieve(self, dataset_id: str, question: str, top_k: int = 5) -> RetrievalResult:
        q_emb = self.embedder.embed_query(question)
        docs = self.store.query(dataset_id, q_emb, top_k=top_k)

        # Build compact context block
        chunks: list[str] = []
        for d in docs:
            header = f"- [score={d.score:.3f}] {d.metadata.get('title', d.id)}"
            chunks.append(header)
            chunks.append(d.text.strip())
        context = "\n".join(chunks).strip()

        return RetrievalResult(context_text=context, docs=docs)
