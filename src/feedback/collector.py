"""User feedback collection: thumbs up/down, corrections, ratings."""

from typing import Any


class FeedbackCollector:
    """Collect and store user feedback on LLM responses."""

    def __init__(self, storage_backend: str = "memory") -> None:
        self.storage_backend = storage_backend
        self._feedback: list[dict] = []

    def record(self, request_id: str, rating: str, correction: str | None = None, metadata: dict | None = None) -> None:
        """Record user feedback (thumbs_up, thumbs_down, correction, rating)."""
        self._feedback.append({
            "request_id": request_id,
            "rating": rating,
            "correction": correction,
            "metadata": metadata or {},
        })

    def get_feedback(self, request_id: str) -> list[dict]:
        """Retrieve all feedback for a specific request."""
        return [f for f in self._feedback if f["request_id"] == request_id]

    def get_stats(self) -> dict[str, Any]:
        """Get aggregate feedback statistics."""
        raise NotImplementedError
