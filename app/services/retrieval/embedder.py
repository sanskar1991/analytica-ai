from __future__ import annotations

from dataclasses import dataclass
from typing import List

from sentence_transformers import SentenceTransformer

from app.core.settings import get_settings


@dataclass(frozen=True)
class Embeddings:
    vectors: list[list[float]]
    model: str


class Embedder:
    """
    SentenceTransformers embedder (free).
    """

    def __init__(self) -> None:
        settings = get_settings()
        self.model_name = settings.embedding_model
        self._model = SentenceTransformer(self.model_name)

    def embed_texts(self, texts: List[str]) -> Embeddings:
        """
        Returns list of vectors (float list).
        """
        vectors = self._model.encode(
            texts,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )
        return Embeddings(vectors=vectors.tolist(), model=self.model_name)

    def embed_query(self, query: str) -> list[float]:
        v = self._model.encode(
            [query],
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False,
        )[0]
        return v.tolist()
