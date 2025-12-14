from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from app.core.errors import BadRequestError
from app.core.settings import get_settings
from app.utils.file_utils import ensure_dir

# Chroma is default in requirements.txt
import chromadb
from chromadb.config import Settings as ChromaSettings


@dataclass(frozen=True)
class RetrievedDoc:
    id: str
    text: str
    metadata: dict[str, Any]
    score: float


class VectorStore:
    """
    Chroma-backed local vector store.
    One collection per dataset_id.
    """

    def __init__(self) -> None:
        settings = get_settings()
        persist_dir = ensure_dir(Path(settings.chroma_persist_dir))
        self._client = chromadb.PersistentClient(
            path=str(persist_dir),
            settings=ChromaSettings(anonymized_telemetry=False),
        )

    def _collection_name(self, dataset_id: str) -> str:
        # Chroma collection names must be simple strings
        return f"ds_{dataset_id.replace('-', '')}"

    def get_or_create_collection(self, dataset_id: str):
        name = self._collection_name(dataset_id)
        return self._client.get_or_create_collection(name=name)

    def reset_collection(self, dataset_id: str) -> None:
        name = self._collection_name(dataset_id)
        try:
            self._client.delete_collection(name)
        except Exception:
            pass

    def upsert(
        self,
        dataset_id: str,
        ids: list[str],
        documents: list[str],
        embeddings: list[list[float]],
        metadatas: Optional[list[dict[str, Any]]] = None,
    ) -> None:
        if not (len(ids) == len(documents) == len(embeddings)):
            raise BadRequestError("ids/documents/embeddings length mismatch.")
        if metadatas is not None and len(metadatas) != len(ids):
            raise BadRequestError("metadatas length mismatch.")

        col = self.get_or_create_collection(dataset_id)
        col.upsert(
            ids=ids,
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
        )

    def query(
        self,
        dataset_id: str,
        query_embedding: list[float],
        top_k: int = 5,
    ) -> list[RetrievedDoc]:
        col = self.get_or_create_collection(dataset_id)
        res = col.query(
            query_embeddings=[query_embedding],
            n_results=int(top_k),
            include=["documents", "metadatas", "distances"],
        )

        docs = res.get("documents", [[]])[0]
        metas = res.get("metadatas", [[]])[0]
        dists = res.get("distances", [[]])[0]

        out: list[RetrievedDoc] = []
        for i in range(len(docs)):
            text = docs[i] if docs else ""
            meta = metas[i] if metas else {}
            dist = float(dists[i]) if dists else 0.0

            # Convert Chroma "distance" to a similarity-like score (rough)
            score = 1.0 / (1.0 + dist)
            out.append(
                RetrievedDoc(
                    id=str(meta.get("chunk_id", f"chunk_{i}")),
                    text=text,
                    metadata=meta or {},
                    score=score,
                )
            )
        return out
