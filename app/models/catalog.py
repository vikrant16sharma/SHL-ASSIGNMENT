import json
from datetime import datetime
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, HttpUrl, ConfigDict, model_validator


class CatalogItem(BaseModel):
    """Represents a single assessment or SHL product catalog item.

    This model defines the core fields we expect from the SHL hosted JSON catalog.
    Because the source is a live remote endpoint, we also preserve unknown fields in
    ``raw_data`` so the system stays resilient when the catalog schema changes.
    """

    entity_id: str = Field(..., description="Unique SHL product identifier.")
    name: str = Field(..., description="Human-readable product or assessment name.")
    link: HttpUrl = Field(..., description="Authoritative SHL product page URL.")
    scraped_at: Optional[datetime] = Field(
        None,
        description="UTC timestamp when the catalog item was last refreshed by SHL."
    )
    job_levels: List[str] = Field(
        default_factory=list,
        description="Normalized list of job levels targeted by this assessment."
    )
    job_levels_raw: Optional[str] = Field(
        None,
        description="Original raw job levels string from the catalog."
    )
    languages: List[str] = Field(
        default_factory=list,
        description="Normalized list of languages supported by this assessment."
    )
    languages_raw: Optional[str] = Field(
        None,
        description="Original raw languages string from the catalog."
    )
    duration: Optional[str] = Field(
        None,
        description="Normalized duration value for the assessment, when available."
    )
    duration_raw: Optional[str] = Field(
        None,
        description="Raw duration text from the catalog."
    )
    status: Optional[str] = Field(
        None,
        description="Catalog status for the item, e.g. \"ok\" or a not-available state."
    )
    remote: Optional[str] = Field(
        None,
        description="Whether the assessment can be taken remotely."
    )
    adaptive: Optional[str] = Field(
        None,
        description="Whether the assessment is adaptive."
    )
    description: Optional[str] = Field(
        None,
        description="Detailed product description from SHL catalog metadata."
    )
    keys: List[str] = Field(
        default_factory=list,
        description="High-level assessment categories or capability tags."
    )
    raw_data: Dict[str, Any] = Field(
        default_factory=dict,
        description="Preserved additional catalog fields not explicitly modeled."
    )

    def infer_test_type(self) -> str:
        """Infer a catalog test type code from SHL product metadata."""
        keys = [(k or "").lower() for k in self.keys or []]
        description = (self.description or "").lower()

        if any(keyword in keys for keyword in ["knowledge", "skills", "technical", "cognitive", "ability", "aptitude"]):
            return "K"
        if any(keyword in keys for keyword in ["personality", "behavior", "style", "preferences"]):
            return "P"
        if any(keyword in keys for keyword in ["situational judgment", "situational", "judgment"]):
            return "S"
        if "personality" in description or "behavior" in description:
            return "P"
        if "knowledge" in description or "skills" in description or "technical" in description:
            return "K"
        return "U"

    @model_validator(mode="before")
    def preserve_raw_data(cls, values: Dict[str, Any]) -> Dict[str, Any]:
        """Keep extra fields in `raw_data` while still validating known fields.

        Pydantic v2 prefers `@model_validator` over the v1 `@root_validator`.
        We use `mode="before"` so the validator receives the raw input mapping.
        Using `model_fields` is the v2 equivalent of the old `__fields__` attribute.
        """
        known_fields = set(cls.model_fields.keys()) - {"raw_data"}
        extras = {k: v for k, v in values.items() if k not in known_fields}
        values.setdefault("raw_data", {}).update(extras)
        return values

    # Pydantic v2 configuration. `model_config` replaces the old `Config` class.
    model_config = ConfigDict(
        extra="ignore",
        json_schema_extra={
            "example": {
                "entity_id": "4302",
                "name": "Global Skills Development Report",
                "link": "https://www.shl.com/products/product-catalog/view/global-skills-development-report/",
                "scraped_at": "2026-05-08T10:40:21.464836+00:00",
                "job_levels": ["Director", "Entry-Level"],
                "languages": [],
                "duration": "",
                "status": "ok",
                "remote": "yes",
                "adaptive": "no",
                "description": "This report is designed to be given to individuals who have completed the Global Skills Assessment (GSA).",
                "keys": ["Ability & Aptitude", "Assessment Exercises"]
            }
        },
    )
