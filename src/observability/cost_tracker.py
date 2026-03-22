"""Cost tracking per user, feature, and prompt version."""

from typing import Any


class CostTracker:
    """Track and attribute LLM costs across dimensions."""

    def __init__(self, pricing: dict[str, dict[str, float]] | None = None) -> None:
        self.pricing = pricing or {}
        self._records: list[dict] = []

    def record(self, model: str, tokens_in: int, tokens_out: int, metadata: dict | None = None) -> float:
        """Record a request's cost. Returns the computed cost."""
        raise NotImplementedError

    def get_cost_by_user(self, user_id: str) -> float:
        """Get total cost attributed to a user."""
        raise NotImplementedError

    def get_cost_by_feature(self, feature: str) -> float:
        """Get total cost attributed to a feature."""
        raise NotImplementedError

    def get_summary(self) -> dict[str, Any]:
        """Get a cost summary across all dimensions."""
        raise NotImplementedError
