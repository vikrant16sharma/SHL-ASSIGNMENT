import json
from unittest.mock import patch

import httpx
import pytest

from app.config.settings import AppSettings
from app.models.catalog import CatalogItem
from app.services.catalog_loader import CatalogLoadError, download_catalog


def test_download_catalog_parses_valid_data(tmp_path):
    sample = [
        {
            "entity_id": "4302",
            "name": "Global Skills Development Report",
            "link": "https://www.shl.com/products/product-catalog/view/global-skills-development-report/",
            "scraped_at": "2026-05-08T10:40:21.464836+00:00",
            "job_levels": ["Director"],
            "languages": [],
            "duration": "",
            "status": "ok",
            "remote": "yes",
            "adaptive": "no",
            "description": "Example description.",
            "keys": ["Ability & Aptitude"],
        }
    ]

    class DummyResponse:
        status_code = 200

        def raise_for_status(self) -> None:
            pass

        @property
        def text(self) -> str:
            return json.dumps(sample)

    with patch("app.services.catalog_loader.httpx.Client") as client_class:
        client_instance = client_class.return_value.__enter__.return_value
        client_instance.get.return_value = DummyResponse()
        items = download_catalog("https://example.com/catalog")

    assert len(items) == 1
    assert isinstance(items[0], CatalogItem)
    assert items[0].entity_id == "4302"
    assert items[0].name == "Global Skills Development Report"


def test_download_catalog_retries_and_fails():
    class BrokenResponse:
        def raise_for_status(self) -> None:
            raise httpx.HTTPStatusError("server error", request=None, response=None)

        @property
        def text(self) -> str:
            return ""

    with patch("app.services.catalog_loader.httpx.Client") as client_class:
        client_instance = client_class.return_value.__enter__.return_value
        client_instance.get.return_value = BrokenResponse()

        with pytest.raises(CatalogLoadError):
            download_catalog("https://example.com/catalog", retries=2)
