from app.retrieval.search import KeywordSearch
from app.models.catalog import CatalogItem


def make_item(eid: str, name: str, desc: str = "", keys=None) -> CatalogItem:
    return CatalogItem(
        entity_id=eid,
        name=name,
        link="https://example.com/",
        description=desc,
        keys=keys or [],
    )


def test_keyword_search_basic():
    items = [
        make_item("1", "Sales Fundamentals", "Learn sales skills", ["Sales", "Soft Skills"]),
        make_item("2", "Advanced Coding", "Python and system design", ["Coding", "Technical"]),
        make_item("3", "Customer Service", "Support and empathy", ["Customer", "Service"]),
    ]

    ks = KeywordSearch()
    ks.index(items)

    results = ks.search("sales skills", top_k=5)
    assert len(results) >= 1
    top_item, score = results[0]
    assert top_item.entity_id == "1"
    assert score > 0

    # Query that matches multiple items
    results2 = ks.search("service", top_k=5)
    assert any(item.entity_id == "3" for item, _ in results2)
