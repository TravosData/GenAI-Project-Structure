"""Cost/latency-aware routing across LLM providers."""

from typing import Any

from src.core.base_llm import BaseLLM


class Router:
    """Route requests to the optimal provider based on cost, latency, and task complexity."""

    def __init__(self, config: dict | None = None) -> None:
        self.config = config or {}
        self.providers: dict[str, BaseLLM] = {}

    def register(self, name: str, client: BaseLLM) -> None:
        """Register a provider for routing."""
        self.providers[name] = client

    async def route(self, request: dict[str, Any]) -> BaseLLM:
        """Select the best provider for a given request."""
        raise NotImplementedError
