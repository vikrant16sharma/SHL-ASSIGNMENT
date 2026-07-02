from typing import List

from fastapi import APIRouter, Depends

from app.config.settings import AppSettings, get_settings
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.catalog_loader import CatalogLoadError, get_catalog_items
from app.services.recommendation import RecommendationEngine

router = APIRouter()


@router.get("/health")
async def health() -> dict[str, str]:
    """Simple health check endpoint.

    This endpoint returns a lightweight status object suitable for load balancers,
    uptime checks, and container orchestration health probes.
    """
    return {"status": "ok"}


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    settings: AppSettings = Depends(get_settings),
) -> ChatResponse:
    """Conversational recommendation endpoint.

    This endpoint is intentionally stateless from the API perspective. All session
    inference is derived from the incoming request payload and the current catalog.
    """
    user_messages = [message.content for message in request.messages if message.role == "user"]
    last_message = user_messages[-1].strip() if user_messages else ""

    if not last_message:
        return ChatResponse(
            reply=(
                "I need a bit more detail to recommend SHL assessments. "
                "Tell me the role, skills, or assessment type you are looking for."
            ),
            recommendations=[],
            end_of_conversation=False,
        )

    engine = RecommendationEngine(settings)

    try:
        catalog_items = get_catalog_items(settings)
    except CatalogLoadError:
        return ChatResponse(
            reply=(
                "The SHL catalog is currently unavailable. Please try again later."
            ),
            recommendations=[],
            end_of_conversation=True,
        )

    payload = engine.handle_conversation(request.messages, catalog_items)
    return ChatResponse(**payload)
