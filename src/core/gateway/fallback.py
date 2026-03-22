"""Provider fallback chains for resilient LLM calls."""

from typing import Any

from src.core.base_llm import BaseLLM


class FallbackChain:
    """Try providers in sequence; fall to the next on failure."""

    def __init__(self, providers: list[BaseLLM] | None = None) -> None:
        self.providers = providers or []

    def add(self, provider: BaseLLM) -> None:
        """Append a provider to the fallback chain."""
        self.providers.append(provider)

    async def execute(self, prompt: str, **kwargs: Any) -> str:
        """Attempt generation across the chain until one succeeds."""
        raise NotImplementedError


FallbackManager = FallbackChain
