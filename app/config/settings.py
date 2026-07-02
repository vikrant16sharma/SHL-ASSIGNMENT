import os
from functools import lru_cache
from pathlib import Path
from typing import Optional

from pydantic import Field, HttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def load_dotenv_file(path: Path) -> None:
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue

        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip()
        if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
            value = value[1:-1]

        os.environ.setdefault(key, value)


dotenv_path = Path(__file__).resolve().parents[2] / ".env"
load_dotenv_file(dotenv_path)


class AppSettings(BaseSettings):
    """Application configuration for the SHL recommendation agent.

    This class centralizes environment configuration and validates values at startup.
    Using a Pydantic settings class has several production advantages:

    - strong typing: catches misconfigured values early
    - validation: ensures URLs and types are correct
    - environment-driven configuration: keeps secrets out of source control
    - centralized defaults: one place to change runtime behavior
    """

    model_config = SettingsConfigDict(
        env_file=None,
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    gemini_api_key: Optional[str] = Field(
        None,
        env="GEMINI_API_KEY",
        description=(
            "API key for the Gemini/Large Language Model service. "
            "This is optional during early development and required only when making LLM calls."
        ),
    )
    gemini_model_name: str = Field(
        "models/gemini-2.5-flash",
        env="GEMINI_MODEL_NAME",
        description="The Gemini model name to use for text generation.",
    )
    catalog_url: HttpUrl = Field(
        "https://tcp-us-prod-rnd.shl.com/voiceRater/shl-ai-hiring/shl_product_catalog.json",
        env="CATALOG_URL",
        description="Hosted SHL product catalog endpoint. This is the only allowed catalog source."
    )
    semantic_model: str = Field(
        "all-MiniLM-L6-v2",
        env="SEMANTIC_MODEL",
        description="SentenceTransformer model name to use for semantic retrieval if available."
    )
    use_semantic: bool = Field(
        False,
        env="USE_SEMANTIC",
        description="Whether to use semantic retrieval with sentence-transformers when available."
    )
    use_faiss: bool = Field(
        False,
        env="USE_FAISS",
        description="Whether to use FAISS for nearest-neighbor semantic search when available."
    )

    @field_validator("gemini_api_key", mode="before")
    @classmethod
    def _load_gemini_key(cls, value):
        if value is not None:
            return value
        return os.environ.get("GEMINI_API_KEY")

    def explain(self) -> str:
        return (
            "AppSettings loads configuration from .env and environment variables. "
            "Use GEMINI_API_KEY for the LLM and CATALOG_URL for the SHL catalog endpoint."
        )

    @property
    def is_catalog_default(self) -> bool:
        return self.catalog_url == "https://tcp-us-prod-rnd.shl.com/voiceRater/shl-ai-hiring/shl_product_catalog.json"


@lru_cache(maxsize=1)
def get_settings() -> AppSettings:
    """Return a cached AppSettings instance for the process.

    Caching the settings object ensures the app only reads environment variables once and
    provides consistent values during runtime. This is a lightweight dependency injection pattern.
    """
    return AppSettings()
