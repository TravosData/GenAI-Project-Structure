"""Pydantic request/response models for the API."""

from dataclasses import dataclass, field


@dataclass
class ChatRequest:
    """Chat completion request."""
    messages: list[dict] = field(default_factory=list)
    model: str = "default"
    temperature: float = 0.7
    max_tokens: int | None = None
    stream: bool = False


@dataclass
class ChatResponse:
    """Chat completion response."""
    id: str = ""
    content: str = ""
    model: str = ""
    usage: dict = field(default_factory=dict)


@dataclass
class QueryRequest:
    """RAG query request."""
    question: str = ""
    top_k: int = 5
    filters: dict = field(default_factory=dict)


@dataclass
class QueryResponse:
    """RAG query response."""
    answer: str = ""
    sources: list[dict] = field(default_factory=list)
    confidence: float = 0.0


@dataclass
class FeedbackRequest:
    """User feedback submission."""
    request_id: str = ""
    rating: str = ""  # thumbs_up, thumbs_down, 1-5
    correction: str | None = None
    comment: str | None = None
