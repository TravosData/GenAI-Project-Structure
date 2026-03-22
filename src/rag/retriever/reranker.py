"""Reranking module for RAG: re-score and re-order retrieved chunks for relevance."""

from typing import Any


class Reranker:
    """Re-rank retrieved documents using a cross-encoder or LLM-based scoring model.

    Typical flow: coarse retrieval (top-50) -> rerank (top-5) -> context assembly.
    Reduces hallucination and improves answer quality by surfacing the most relevant chunks.
    """

    def __init__(self, model: str = "cross-encoder", top_k: int = 5) -> None:
        self.model = model
        self.top_k = top_k

    async def rerank(self, query: str, documents: list[dict[str, Any]]) -> list[dict[str, Any]]:
        """Re-score and re-order documents by relevance to the query.

        Args:
            query: The user's question.
            documents: List of retrieved chunks with 'content' and optional 'metadata'.

        Returns:
            Top-k documents sorted by relevance score (highest first).
        """
        raise NotImplementedError

    async def score(self, query: str, document: str) -> float:
        """Score a single query-document pair. Returns relevance score (0-1)."""
        raise NotImplementedError

    async def batch_score(self, query: str, documents: list[str]) -> list[float]:
        """Score multiple documents against a query in a single batch call."""
        raise NotImplementedError
