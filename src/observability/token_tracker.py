"""Per-request token usage attribution."""

from dataclasses import dataclass, field


@dataclass
class TokenUsage:
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    cached_tokens: int = 0


class TokenTracker:
    """Track token consumption per request, user, and feature."""

    def __init__(self) -> None:
        self._history: list[dict] = []

    def record(self, request_id: str, usage: TokenUsage, metadata: dict | None = None) -> None:
        """Record token usage for a request."""
        self._history.append({"request_id": request_id, "usage": usage, "metadata": metadata or {}})

    def get_total(self) -> TokenUsage:
        """Get aggregate token usage across all tracked requests."""
        raise NotImplementedError

    def get_by_user(self, user_id: str) -> TokenUsage:
        """Get aggregate token usage for a specific user."""
        raise NotImplementedError
