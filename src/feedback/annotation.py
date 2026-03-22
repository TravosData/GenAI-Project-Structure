"""Flag and annotate bad LLM outputs for review."""

from typing import Any


class Annotator:
    """Allow reviewers to flag, tag, and annotate LLM outputs."""

    def __init__(self) -> None:
        self._annotations: list[dict] = []

    def flag(self, request_id: str, reason: str, severity: str = "medium") -> None:
        """Flag a response as problematic."""
        self._annotations.append({
            "request_id": request_id,
            "reason": reason,
            "severity": severity,
        })

    def annotate(self, request_id: str, label: str, notes: str = "") -> None:
        """Add a label and notes to a response for training data curation."""
        raise NotImplementedError

    def get_flagged(self, severity: str | None = None) -> list[dict]:
        """Retrieve flagged responses, optionally filtered by severity."""
        raise NotImplementedError
