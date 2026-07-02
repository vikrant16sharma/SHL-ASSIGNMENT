from typing import List, Literal, Optional

from pydantic import BaseModel, Field, HttpUrl, field_validator


class Message(BaseModel):
    """A single message in the stateless conversation history."""

    role: Literal["user", "assistant"] = Field(
        ..., description="The role of the conversation participant."
    )
    content: str = Field(..., description="The text content of the message.")

    @field_validator("content")
    def content_must_not_be_empty(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Message content must not be empty.")
        return value


class Recommendation(BaseModel):
    """A single SHL assessment recommendation returned by the chat API."""

    name: str = Field(..., description="Assessment name for display in the recommendation list.")
    url: HttpUrl = Field(..., description="Authoritative SHL link for the recommended assessment.")
    test_type: str = Field(..., description="SHL assessment type code from the catalog.")


class ChatRequest(BaseModel):
    """Incoming request schema for the conversational recommendation endpoint."""

    messages: List[Message] = Field(
        ..., description="Stateless conversation history with user and assistant messages."
    )
    session_id: Optional[str] = Field(
        None,
        description=(
            "Optional session identifier for tracking a stateless conversation. "
            "The service does not require it, but clients may supply it for correlation."
        ),
    )

    @field_validator("messages")
    def messages_cannot_be_empty(cls, value: List[Message]) -> List[Message]:
        if not value:
            raise ValueError("At least one message must be provided.")
        return value


class ChatResponse(BaseModel):
    """Outgoing response schema for the conversational recommendation endpoint."""

    reply: str = Field(..., description="Agent answer to the user's message.")
    recommendations: List[Recommendation] = Field(
        default_factory=list,
        description="A list of SHL assessment recommendations derived from the catalog."
    )
    end_of_conversation: bool = Field(
        False,
        description=(
            "Indicates whether the agent believes the conversation has reached a natural end. "
            "If false, the client can prompt the user for additional information."
        ),
    )
