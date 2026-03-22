"""RAG query engine: retrieve, augment, generate."""

from typing import Any


class QueryEngine:
    """Orchestrate the full RAG pipeline: retrieve context, augment the prompt, generate a response."""

    def __init__(self, retriever: Any = None, llm: Any = None, config: dict | None = None) -> None:
        self.retriever = retriever
        self.llm = llm
        self.config = config or {}

    async def query(self, question: str, **kwargs: Any) -> dict:
        """Run the full retrieve-augment-generate pipeline."""
        raise NotImplementedError

    async def retrieve(self, question: str, top_k: int = 5) -> list[dict]:
        """Retrieve relevant context chunks."""
        raise NotImplementedError

    def augment_prompt(self, question: str, contexts: list[dict]) -> str:
        """Build the augmented prompt from question + retrieved contexts."""
        raise NotImplementedError
