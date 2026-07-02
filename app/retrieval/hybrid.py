from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Sequence, Tuple

from app.models.catalog import CatalogItem
from app.retrieval.search import KeywordSearch
from app.retrieval.semantic import SemanticSearch


class HybridSearch:
    """Combines keyword and semantic retrieval to improve relevance."""

    def __init__(
        self,
        semantic_model: str = "all-MiniLM-L6-v2",
        use_semantic: bool = False,
        use_faiss: bool = False,
    ) -> None:
        self.keyword = KeywordSearch()
        self.semantic = SemanticSearch(model_name=semantic_model, use_faiss=use_faiss)
        self.use_semantic = use_semantic and self.semantic.is_available()
        self._items: List[CatalogItem] = []

    def index(self, items: Sequence[CatalogItem]) -> None:
        self._items = list(items)
        self.keyword.index(items)
        if not self.use_semantic:
            return
        try:
            self.semantic.index(items)
        except Exception:
            self.use_semantic = False
            self.semantic = SemanticSearch(model_name=self.semantic.model_name, use_faiss=False)

    def search(self, query: str, top_k: int = 10) -> List[Tuple[CatalogItem, float]]:
        keyword_results = self.keyword.search(query, top_k=top_k)
        semantic_results = self.semantic.search(query, top_k=top_k) if self.semantic.is_available() else []

        if not semantic_results:
            return [(item, float(score)) for item, score in keyword_results]

        combined_scores: Dict[str, float] = defaultdict(float)
        item_map: Dict[str, CatalogItem] = {}

        for item, score in keyword_results:
            combined_scores[item.entity_id] += float(score) * 1.0
            item_map[item.entity_id] = item

        for item, score in semantic_results:
            combined_scores[item.entity_id] += float(score) * 2.0
            item_map[item.entity_id] = item

        ranked = sorted(
            combined_scores.items(),
            key=lambda kv: (-kv[1], kv[0]),
        )[:top_k]

        return [(item_map[item_id], score) for item_id, score in ranked]
