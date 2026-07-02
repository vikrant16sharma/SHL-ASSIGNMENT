"""Recommendation and conversation manager logic.

This module contains the higher-level orchestration required to turn a user
conversation into catalog-based recommendations, clarification requests, and
refusal decisions.
"""
from __future__ import annotations

import re
from typing import List, Optional

from app.config.settings import AppSettings
from app.llm.gemini_client import GeminiClient
from app.models.catalog import CatalogItem
from app.prompts.templates import CLARIFICATION_PROMPT, RECOMMENDATION_PROMPT, REFUSAL_PROMPT, SYSTEM_PROMPT
from app.retrieval.hybrid import HybridSearch
from app.schemas.chat import Message


class RecommendationEngine:
    """Engine to handle retrieval, recommendation, and dialog decisions."""

    def __init__(self, settings: AppSettings) -> None:
        self.settings = settings
        self.gemini = GeminiClient(settings)
        self.retriever = HybridSearch(
            semantic_model=settings.semantic_model,
            use_semantic=settings.use_semantic,
            use_faiss=settings.use_faiss,
        )

    def load_catalog(self, catalog_items: List[CatalogItem]) -> None:
        self.retriever.index(catalog_items)

    def _extract_user_text(self, messages: List[Message]) -> str:
        return " ".join(m.content for m in messages if m.role == "user").strip()

    def should_refuse(self, conversation_text: str) -> bool:
        """Detect obvious off-topic or unsupported requests."""
        off_topic_triggers = ["weather", "news", "sports", "joke", "song", "legal", "law", "salary", "safety"]
        lowered = conversation_text.lower()
        return any(trigger in lowered for trigger in off_topic_triggers)

    def needs_clarification(self, conversation_text: str) -> bool:
        """Ask for clarification when the conversation is too vague or underspecified."""
        lowered = conversation_text.lower()
        if "assessment" not in lowered and "recommend" not in lowered and "test" not in lowered:
            return True
        if len(conversation_text.split()) < 6:
            return True
        clarifying_tokens = [
            "role", "developer", "manager", "technical", "personality", "cognitive", "skills",
            "experience", "level", "seniority", "team", "candidate", "behavior",
        ]
        if not any(token in lowered for token in clarifying_tokens):
            return True
        return False

    def _extract_comparison_targets(self, text: str) -> Optional[tuple[str, str]]:
        patterns = [
            r"difference between\s+(.+?)\s+and\s+(.+)",
            r"compare\s+(.+?)\s+(?:and|with)\s+(.+)",
            r"what is the difference between\s+(.+?)\s+and\s+(.+)",
        ]
        lowered = text.lower()
        for pattern in patterns:
            match = re.search(pattern, lowered)
            if match:
                return match.group(1).strip(), match.group(2).strip()
        return None

    def _find_catalog_item(self, query: str, items: List[CatalogItem]) -> Optional[CatalogItem]:
        query = query.lower().strip()
        exact_matches = [item for item in items if item.name.lower() == query]
        if exact_matches:
            return exact_matches[0]

        contains_matches = [item for item in items if query in item.name.lower()]
        if contains_matches:
            return contains_matches[0]

        tokens = [token for token in re.findall(r"\w+", query) if token]
        if not tokens:
            return None
        for item in items:
            name_tokens = set(re.findall(r"\w+", item.name.lower()))
            if all(token in name_tokens for token in tokens):
                return item
        return None

    def compare(self, message_text: str, catalog_items: List[CatalogItem]) -> dict:
        targets = self._extract_comparison_targets(message_text)
        if not targets:
            return self.clarify()

        left_name, right_name = targets
        left_item = self._find_catalog_item(left_name, catalog_items)
        right_item = self._find_catalog_item(right_name, catalog_items)

        if not left_item or not right_item:
            return {
                "reply": (
                    "I could not locate both items in the SHL catalog. "
                    "Please use exact SHL product names from the catalog."
                ),
                "recommendations": [],
                "end_of_conversation": False,
            }

        reply = (
            f"{left_item.name} is a {left_item.infer_test_type()}-type SHL assessment. "
            f"{right_item.name} is a {right_item.infer_test_type()}-type SHL assessment. "
            f"Here is what differentiates them:\n"
            f"- {left_item.name}: {left_item.description or 'No catalog description available.'}\n"
            f"- {right_item.name}: {right_item.description or 'No catalog description available.'}"
        )

        return {
            "reply": reply,
            "recommendations": [],
            "end_of_conversation": False,
        }

    def recommend(self, conversation_text: str, catalog_items: List[CatalogItem], top_k: int = 5) -> dict:
        """Return a recommendation response payload based on the full user conversation."""
        self.load_catalog(catalog_items)

        results = self.retriever.search(conversation_text, top_k=top_k)
        recommendations = [
            {
                "name": item.name,
                "url": str(item.link),
                "test_type": item.infer_test_type(),
            }
            for item, _ in results
        ]

        if not recommendations:
            return {
                "reply": (
                    "I could not find assessments that match the current conversation well. "
                    "Please provide additional details about the role, skills, or assessment type."
                ),
                "recommendations": [],
                "end_of_conversation": False,
            }

        explanation = self.gemini.explain_recommendations(
            RECOMMENDATION_PROMPT.format(
                user_message=conversation_text,
                items="\n".join([f"- {item['name']}" for item in recommendations]),
            ),
            retrieved_items="\n".join([item[0].name for item in results]),
        )

        return {
            "reply": explanation,
            "recommendations": recommendations,
            "end_of_conversation": False,
        }

    def handle_conversation(self, messages: List[Message], catalog_items: List[CatalogItem]) -> dict:
        user_text = self._extract_user_text(messages)

        if self.should_refuse(user_text):
            return self.refuse()

        if self._extract_comparison_targets(user_text):
            return self.compare(user_text, catalog_items)

        if self.needs_clarification(user_text):
            return self.clarify()

        return self.recommend(user_text, catalog_items)

    def clarify(self) -> dict:
        return {
            "reply": CLARIFICATION_PROMPT.strip(),
            "recommendations": [],
            "end_of_conversation": False,
        }

    def refuse(self) -> dict:
        return {
            "reply": REFUSAL_PROMPT.strip(),
            "recommendations": [],
            "end_of_conversation": True,
        }
