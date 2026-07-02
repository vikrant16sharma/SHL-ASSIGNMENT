from app.config.settings import AppSettings
from app.models.catalog import CatalogItem
from app.services.recommendation import RecommendationEngine


def make_item(eid: str, name: str, description: str = "", keys=None) -> CatalogItem:
    return CatalogItem(
        entity_id=eid,
        name=name,
        link="https://example.com/",
        description=description,
        keys=keys or [],
    )


def test_recommendation_engine_recommends_based_on_keywords():
    settings = AppSettings()
    engine = RecommendationEngine(settings)

    items = [
        make_item("1", "Sales Fundamentals", "Learn sales skills", ["Sales", "Soft Skills"]),
        make_item("2", "Advanced Coding", "Python and system design", ["Coding", "Technical"]),
    ]

    result = engine.recommend("entry-level sales assessment", items, top_k=2)
    assert result["recommendations"]
    assert any(rec["name"] == "Sales Fundamentals" for rec in result["recommendations"])
    assert all("url" in rec and "test_type" in rec for rec in result["recommendations"])
    assert "These results are based on the retrieved SHL catalog items" in result["reply"]


def test_recommendation_engine_clarifies_vague_queries():
    settings = AppSettings()
    engine = RecommendationEngine(settings)

    assert engine.needs_clarification("need help") is True
    assert engine.clarify()["reply"].startswith("The user request is missing necessary detail.")


def test_recommendation_engine_refuses_off_topic():
    settings = AppSettings()
    engine = RecommendationEngine(settings)

    assert engine.should_refuse("Tell me a joke") is True
    assert engine.refuse()["end_of_conversation"] is True
