"""Query rewriting for RAG: expand, decompose, and transform queries before retrieval."""

from typing import Any


class QueryRewriter:
    """Transform user queries to improve retrieval quality.

    Strategies:
    - Expansion: add synonyms, related terms
    - Decomposition: split complex questions into sub-queries
    - HyDE: generate hypothetical answer, embed that instead
    - Step-back: generalize the question for broader retrieval
    """

    def __init__(self, strategy: str = "expansion", llm: Any = None) -> None:
        self.strategy = strategy
        self.llm = llm

    async def rewrite(self, query: str) -> str | list[str]:
        """Rewrite a query using the configured strategy. May return multiple sub-queries."""
        raise NotImplementedError

    async def expand(self, query: str) -> str:
        """Add synonyms and related terms to broaden recall."""
        raise NotImplementedError

    async def decompose(self, query: str) -> list[str]:
        """Split a complex question into independent sub-queries."""
        raise NotImplementedError

    async def hyde(self, query: str) -> str:
        """Generate a Hypothetical Document Embedding: create a hypothetical answer,
        then use its embedding for retrieval instead of the raw query."""
        raise NotImplementedError

    async def step_back(self, query: str) -> str:
        """Generalize the query to retrieve broader context first."""
        raise NotImplementedError
