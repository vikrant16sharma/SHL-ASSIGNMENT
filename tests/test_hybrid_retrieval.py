from app.models.catalog import CatalogItem
from app.retrieval.hybrid import HybridSearch


def make_item(eid: str, name: str, desc: str = "", keys=None) -> CatalogItem:
    return CatalogItem(
        entity_id=eid,
        name=name,
        link="https://example.com/",
        description=desc,
        keys=keys or [],
    )


def test_hybrid_search_falls_back_to_keyword_when_semantic_unavailable():
    items = [
        make_item("1", "Sales Fundamentals", "Learn sales skills", ["Sales", "Soft Skills"]),
        make_item("2", "Advanced Coding", "Python and system design", ["Coding", "Technical"]),
    ]

    search = HybridSearch(use_faiss=False)
    search.index(items)

    results = search.search("sales skills", top_k=3)
    assert results
    assert results[0][0].entity_id == "1"


def test_hybrid_search_combines_keyword_and_semantic_scores_when_available(monkeypatch):
    items = [
        make_item("1", "Sales Fundamentals", "Learn sales skills", ["Sales"]),
        make_item("2", "Customer Service", "Support and empathy", ["Service"]),
    ]

    class DummySemantic:
        def __init__(self):
            self._items = items

        def is_available(self):
            return True

        def index(self, items):
            pass

        def search(self, query, top_k=10):
            return [(items[1], 0.9), (items[0], 0.5)]

    search = HybridSearch(use_faiss=False)
    monkeypatch.setattr(search, "semantic", DummySemantic())
    search.index(items)

    results = search.search("service", top_k=2)
    assert results[0][0].entity_id == "2"
