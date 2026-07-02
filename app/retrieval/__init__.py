"""Retrieval package.

This package will contain different retrieval implementations: keyword, semantic,
and hybrid search. We start with a simple, well-tested KeywordSearch as a
baseline and a stable interface that later implementations will follow.

Design notes:
- Keep retrieval implementations independent from storage (they accept lists of
  `CatalogItem`), making them easy to test.
- Start simple: keyword search over `name`, `description`, and `keys`.
"""

from .search import KeywordSearch

__all__ = ["KeywordSearch"]
