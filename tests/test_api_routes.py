from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_requires_more_detail():
    response = client.post(
        "/chat",
        json={
            "messages": [
                {"role": "user", "content": "sales"}
            ]
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["recommendations"] == []
    assert payload["end_of_conversation"] is False
    assert "missing necessary detail" in payload["reply"].lower()


def test_chat_refuses_off_topic():
    response = client.post(
        "/chat",
        json={
            "messages": [
                {"role": "user", "content": "Tell me a joke"}
            ]
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["end_of_conversation"] is True
    assert "off-topic" in payload["reply"].lower()


def test_chat_recommends_when_query_is_valid():
    response = client.post(
        "/chat",
        json={
            "messages": [
                {"role": "user", "content": "Recommend an SHL assessment for sales skills"}
            ]
        },
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["recommendations"] is not None
    assert "These results are based on the retrieved SHL catalog items" in payload["reply"]
