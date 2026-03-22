"""Automated quality scoring for LLM responses."""

from typing import Any


class QualityScorer:
    """Automatically score LLM response quality using heuristics and model-based judges."""

    def __init__(self, config: dict | None = None) -> None:
        self.config = config or {}

    def score_relevance(self, question: str, response: str) -> float:
        """Score how relevant the response is to the question (0-1)."""
        raise NotImplementedError

    def score_coherence(self, response: str) -> float:
        """Score the coherence and fluency of the response (0-1)."""
        raise NotImplementedError

    def score_groundedness(self, response: str, sources: list[str]) -> float:
        """Score how well the response is grounded in provided sources (0-1)."""
        raise NotImplementedError

    def score(self, question: str, response: str, sources: list[str] | None = None) -> dict[str, float]:
        """Run all quality checks and return a composite score."""
        raise NotImplementedError
