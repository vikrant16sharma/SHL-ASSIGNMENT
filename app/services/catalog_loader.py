import json
from typing import List

import httpx
from pydantic import ValidationError

from app.config.settings import AppSettings, get_settings
from app.models.catalog import CatalogItem


class CatalogLoadError(Exception):
    """Raised when the SHL catalog cannot be downloaded or parsed."""


class CatalogCache:
    """In-memory catalog cache for production-safe startup loading."""

    def __init__(self) -> None:
        self._items: List[CatalogItem] = []
        self._loaded = False

    @property
    def items(self) -> List[CatalogItem]:
        return self._items

    @property
    def is_loaded(self) -> bool:
        return self._loaded

    def load(self, settings: AppSettings) -> None:
        """Download and parse the SHL catalog into Pydantic models.

        Startup loading is preferable because it fails fast: the app will not start with
        a broken catalog configuration. In production, this avoids delayed failures in
        request handling and makes root-cause diagnosis easier.
        """
        self._items = download_catalog(settings.catalog_url)
        self._loaded = True


_cache = CatalogCache()


def download_catalog(url: str, timeout_seconds: float = 20.0, retries: int = 3) -> List[CatalogItem]:
    """Download catalog JSON, validate it, and convert it to Pydantic models."""
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            with httpx.Client(timeout=timeout_seconds) as client:
                # The `catalog_url` in `AppSettings` is a Pydantic `HttpUrl` instance.
                # `httpx` expects a plain `str` or `httpx.URL` object — passing
                # `HttpUrl` directly causes a TypeError at runtime. Cast to `str`
                # to ensure compatibility and avoid surprises when configuration
                # objects use rich types.
                safe_url = str(url)
                response = client.get(safe_url)
                response.raise_for_status()
                raw_text = response.text
                data = json.loads(raw_text, strict=False)
                if not isinstance(data, list):
                    raise CatalogLoadError("Catalog JSON must be a top-level list of items.")
                items: list[CatalogItem] = []
                for index, item_payload in enumerate(data):
                    try:
                        items.append(CatalogItem(**item_payload))
                    except ValidationError as exc:
                        raise CatalogLoadError(
                            f"Catalog item at index {index} failed validation: {exc}"
                        ) from exc
                return items
        except (httpx.HTTPError, json.JSONDecodeError, CatalogLoadError) as exc:
            last_error = exc
            if attempt == retries:
                raise CatalogLoadError(
                    f"Failed to load catalog after {retries} attempts: {exc}"
                ) from exc
    raise CatalogLoadError("Unexpected error while loading catalog.")


def get_catalog_items(settings: AppSettings = get_settings()) -> List[CatalogItem]:
    """Return cached catalog items, loading them on first request if needed."""
    if not _cache.is_loaded:
        _cache.load(settings)
    return _cache.items
