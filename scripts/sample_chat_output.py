import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

samples = [
    (
        "off-topic",
        {"messages": [{"role": "user", "content": "Tell me a joke"}]},
    ),
    (
        "valid recommendation",
        {"messages": [{"role": "user", "content": "Recommend an SHL assessment for sales skills"}]},
    ),
]

for description, payload in samples:
    response = client.post("/chat", json=payload)
    print("===", description.upper(), "===")
    print("status:", response.status_code)
    print(json.dumps(response.json(), indent=2))
    print()
