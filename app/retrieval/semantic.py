from __future__ import annotations

from typing import List, Optional, Sequence, Tuple

try:
    import faiss  # type: ignore
except ImportError:  # pragma: no cover
    faiss = None

try:
    from sentence_transformers import SentenceTransformer
except ImportError:  # pragma: no cover
    SentenceTransformer = None

try:
    import numpy as np
except ImportError:  # pragma: no cover
    np = None

from app.models.catalog import CatalogItem


class SemanticSearch:
    """Semantic retrieval layer using sentence embeddings and optional FAISS."""

    def __init__(self, model_name: str = "all-MiniLM-L6-v2", use_faiss: bool = True) -> None:
        self.model_name = model_name
        self.model: Optional[SentenceTransformer] = None
        self.use_faiss = bool(use_faiss and faiss is not None)
        self._items: List[CatalogItem] = []
        self._embeddings: Optional["np.ndarray"] = None
        self._faiss_index = None

    def is_available(self) -> bool:
        return SentenceTransformer is not None and np is not None

    def _load_model(self) -> None:
        if self.model is None:
            if SentenceTransformer is None:
                raise RuntimeError(
                    "sentence-transformers is not installed; install it to use semantic search."
                )
            self.model = SentenceTransformer(self.model_name)

    def _embed_texts(self, texts: List[str]) -> "np.ndarray":
        if np is None:
            raise RuntimeError("numpy is required for semantic search.")
        self._load_model()
        embeddings = self.model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
        if embeddings.ndim == 1:
            embeddings = embeddings[np.newaxis, :]
        return embeddings.astype(np.float32)

    def _catalog_text(self, item: CatalogItem) -> str:
        parts = [item.name or "", item.description or ""]
        parts += item.keys or []
        return " ".join(part for part in parts if part)

    def index(self, items: Sequence[CatalogItem]) -> None:
        self._items = list(items)
        self._embeddings = None
        self._faiss_index = None

        if not self._items or not self.is_available():
            return

        texts = [self._catalog_text(item) for item in self._items]
        self._embeddings = self._embed_texts(texts)

        if self.use_faiss and self._embeddings is not None:
            dimension = self._embeddings.shape[1]
            self._faiss_index = faiss.IndexFlatIP(dimension)
            self._faiss_index.add(self._embeddings)

    def search(self, query: str, top_k: int = 10) -> List[Tuple[CatalogItem, float]]:
        if self._embeddings is None or not query.strip() or not self.is_available():
            return []

        query_embedding = self._embed_texts([query])
        if self._faiss_index is not None:
            distances, indices = self._faiss_index.search(query_embedding, min(top_k, len(self._items)))
            return [
                (self._items[idx], float(distances[0][rank]))
                for rank, idx in enumerate(indices[0])
                if idx != -1
            ]

        similarities = self._embeddings @ query_embedding[0]
        ranked_indices = list(np.argsort(-similarities)[:top_k])
        return [(self._items[idx], float(similarities[idx])) for idx in ranked_indices]


class SemanticSearchUnavailable(Exception):
    pass
