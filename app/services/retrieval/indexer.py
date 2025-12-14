from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.services.retrieval.embedder import Embedder
from app.services.retrieval.vector_store import VectorStore


@dataclass(frozen=True)
class MetadataChunk:
    chunk_id: str
    title: str
    text: str
    metadata: dict[str, Any]


class MetadataIndexer:
    """
    Turns dataset metadata into searchable text chunks and indexes them.
    """

    def __init__(self) -> None:
        self.embedder = Embedder()
        self.store = VectorStore()

    def build_chunks(self, dataset_id: str, metadata: dict[str, Any]) -> list[MetadataChunk]:
        chunks: list[MetadataChunk] = []

        # Dataset summary chunk
        summary = (metadata.get("summary") or "").strip()
        if summary:
            chunks.append(
                MetadataChunk(
                    chunk_id=f"{dataset_id}:summary",
                    title="Dataset Summary",
                    text=summary,
                    metadata={"chunk_id": f"{dataset_id}:summary", "title": "Dataset Summary", "type": "summary"},
                )
            )

        # Column chunks
        for col in (metadata.get("columns") or []):
            name = col.get("name", "")
            sem = col.get("semantic_type", "unknown")
            dtype = col.get("dtype", "")
            nulls = col.get("null_count", 0)
            uniques = col.get("unique_count", 0)
            samples = col.get("sample_values", []) or []

            text = (
                f"Column: {name}\n"
                f"- dtype: {dtype}\n"
                f"- semantic_type: {sem}\n"
                f"- null_count: {nulls}\n"
                f"- unique_count: {uniques}\n"
                f"- samples: {samples[:5]}\n"
            )

            chunk_id = f"{dataset_id}:col:{name}"
            chunks.append(
                MetadataChunk(
                    chunk_id=chunk_id,
                    title=f"Column '{name}'",
                    text=text,
                    metadata={
                        "chunk_id": chunk_id,
                        "title": f"Column '{name}'",
                        "type": "column",
                        "column": name,
                        "semantic_type": sem,
                    },
                )
            )

        # Glossary chunk(s) if present
        glossary = metadata.get("glossary") or {}
        cols_gloss = (glossary.get("columns") or {}) if isinstance(glossary, dict) else {}
        if cols_gloss:
            lines = ["Glossary:"]
            for col_name, entry in cols_gloss.items():
                meaning = (entry or {}).get("meaning", "")
                synonyms = (entry or {}).get("synonyms", [])
                notes = (entry or {}).get("notes", "")
                lines.append(f"- {col_name}: {meaning} | synonyms={synonyms} | notes={notes}")
            g_text = "\n".join(lines)

            chunks.append(
                MetadataChunk(
                    chunk_id=f"{dataset_id}:glossary",
                    title="Glossary",
                    text=g_text,
                    metadata={"chunk_id": f"{dataset_id}:glossary", "title": "Glossary", "type": "glossary"},
                )
            )

        return chunks

    def index_metadata(self, dataset_id: str, metadata: dict[str, Any], reset: bool = True) -> int:
        """
        Index metadata chunks into vector store.
        """
        if reset:
            self.store.reset_collection(dataset_id)

        chunks = self.build_chunks(dataset_id, metadata)
        if not chunks:
            return 0

        texts = [c.text for c in chunks]
        ids = [c.chunk_id for c in chunks]
        metas = [c.metadata for c in chunks]

        emb = self.embedder.embed_texts(texts)
        self.store.upsert(dataset_id=dataset_id, ids=ids, documents=texts, embeddings=emb.vectors, metadatas=metas)

        return len(chunks)
