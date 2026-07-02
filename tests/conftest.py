import os
from pathlib import Path

import pytest


@pytest.fixture(autouse=True)
def set_env_dotenv(tmp_path, monkeypatch):
    """Ensure tests use the local .env values when needed."""
    env_path = Path(__file__).resolve().parents[1] / ".env"
    if env_path.exists():
        monkeypatch.setenv("DOTENV_PATH", str(env_path))
    yield
