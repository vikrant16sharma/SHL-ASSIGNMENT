"""Simple keyword retrieval implementation.

Problem faced:
- We need a lightweight retrieval method for initial recommendations without
  pulling heavy ML dependencies during early development and testing.

Solution implemented:
- `KeywordSearch` builds an inverted index mapping normalized tokens to item ids.
- It searches across `name`, `description`, and `keys` fields and ranks by
  token occurrence counts (simple TF-style ranking). This provides a fast,
  easy-to-reason-about baseline for recommendations.

Production tips:
- Replace or augment this with semantic embeddings and FAISS for better recall.
- Keep the interface stable (`index(items)` and `search(query, top_k)`) to allow
  swapping implementations later without changing higher-level code.

"""
from __future__ import annotations

from collections import defaultdict, Counter
from typing import Dict, List, Sequence, Tuple
import re

from app.models.catalog import CatalogItem


def _tokenize(text: str) -> List[str]:
    # Basic whitespace + punctuation tokenizer; lowercasing for normalization.
    return re.findall(r"\w+", text.lower())


class KeywordSearch:
    """In-memory inverted index for keyword search over catalog items.

    API:
    - `index(items: Sequence[CatalogItem])` builds the index
    - `search(query: str, top_k: int)` returns a list of (item, score)
    """

    def __init__(self) -> None:
        self._index: Dict[str, Dict[str, int]] = defaultdict(dict)
        self._items: Dict[str, CatalogItem] = {}

    def index(self, items: Sequence[CatalogItem]) -> None:
        """Build inverted index from provided catalog items.

        We store term frequencies per item for simple scoring.
        """
        self._index.clear()
        self._items.clear()
        for item in items:
            self._items[item.entity_id] = item
            text_parts = [item.name or "", item.description or ""]
            text_parts += item.keys or []
            tokens = []
            for part in text_parts:
                tokens.extend(_tokenize(part))
            freqs = Counter(tokens)
            for token, count in freqs.items():
                self._index[token][item.entity_id] = count

    def search(self, query: str, top_k: int = 10) -> List[Tuple[CatalogItem, int]]:
        """Search for matching items and return top_k results.

        Score is the sum of token frequencies for matched tokens.
        """
        tokens = _tokenize(query)
        if not tokens:
            return []
        scores: Dict[str, int] = defaultdict(int)
        for token in tokens:
            posting = self._index.get(token, {})
            for item_id, freq in posting.items():
                scores[item_id] += freq

        # Return top_k items sorted by score (desc), then by entity_id
        ranked = sorted(scores.items(), key=lambda x: (-x[1], x[0]))[:top_k]
        return [(self._items[item_id], score) for item_id, score in ranked]
