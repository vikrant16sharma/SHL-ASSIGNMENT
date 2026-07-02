from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_chat_request_schema_requires_messages():
    response = client.post("/chat", json={"messages": []})
    assert response.status_code == 422


def test_chat_recommends_with_conversation_history():
    payload = {
        "messages": [
            {"role": "user", "content": "I need an assessment for a mid-level Java developer with stakeholder communication."}
        ]
    }
    response = client.post("/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "reply" in data
    assert isinstance(data["recommendations"], list)
    assert all("name" in item and "url" in item and "test_type" in item for item in data["recommendations"])


def test_chat_compares_products_from_catalog():
    payload = {
        "messages": [
            {"role": "user", "content": "What is the difference between OPQ and GSA?"}
        ]
    }
    response = client.post("/chat", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert data["recommendations"] == []
    assert "difference" in data["reply"].lower() or "could not locate" in data["reply"].lower()
