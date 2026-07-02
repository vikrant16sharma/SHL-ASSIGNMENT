"""Gemini client wrapper.

This module encapsulates the LLM interaction layer using the Google Generative AI SDK.
It handles authentication, model configuration, and error handling for production use.
"""
import json
import logging
from typing import Any, Dict, Optional

try:
    import google.generativeai as genai
except ImportError:
    genai = None

from app.config.settings import AppSettings

logger = logging.getLogger(__name__)


class GeminiClient:
    """Client wrapper around the Gemini API.

    Handles authentication, model initialization, and safe error handling.
    Falls back to placeholder responses if the API key is not configured.
    """

    def __init__(self, settings: AppSettings) -> None:
        self.api_key = settings.gemini_api_key
        self.model_name = getattr(settings, "gemini_model_name", "models/gemini-2.5-flash")
        self._model = None
        if self.api_key and genai is not None:
            try:
                genai.configure(api_key=self.api_key)
                self._model = genai.GenerativeModel(self.model_name)
            except Exception as exc:
                logger.error("Failed to initialize Gemini model: %s", exc)
                self._model = None

    def is_configured(self) -> bool:
        return bool(self.api_key and self._model is not None)

    def explain_recommendations(self, prompt: str, retrieved_items: str) -> str:
        """Generate a natural-language explanation of the recommendations.

        Falls back to a placeholder if Gemini is not configured.
        """
        if not self.is_configured():
            return (
                "These results are based on the retrieved SHL catalog items. "
                "Natural language explanation will be generated when Gemini API is configured."
            )

        try:
            response = self._model.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.7,
                    "max_output_tokens": 500,
                },
            )
            if response.text:
                return response.text
        except Exception as exc:
            logger.warning("Gemini API call failed: %s", exc)
            return (
                "These results are based on the retrieved SHL catalog items. "
                "A natural-language explanation could not be generated at this time."
            )

        return (
            "These results are based on the retrieved SHL catalog items. "
            "Please review the recommended assessments."
        )

    def classify_intent(self, user_message: str) -> Dict[str, Any]:
        """Classify user intent using Gemini.

        Falls back to a simple placeholder if not configured.
        """
        if not self.is_configured():
            return {
                "intent": "recommendation",
                "needs_clarification": False,
            }

        try:
            classification_prompt = f"""Classify the following user message. Respond with JSON only:
{{
  "intent": "recommendation" | "comparison" | "off_topic" | "clarification_needed",
  "needs_clarification": true | false
}}

User message: {user_message}
"""
            response = self._model.generate_content(
                classification_prompt,
                generation_config={
                    "temperature": 0.3,
                    "max_output_tokens": 100,
                },
            )
            if response.text:
                try:
                    return json.loads(response.text)
                except json.JSONDecodeError:
                    logger.warning("Could not parse Gemini response as JSON")
        except Exception as exc:
            logger.warning("Gemini classification failed: %s", exc)

        return {
            "intent": "recommendation",
            "needs_clarification": False,
        }
