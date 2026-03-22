"""Anthropic / Claude client implementation."""

from typing import Any, AsyncIterator

from src.core.base_llm import BaseLLM


class AnthropicClient(BaseLLM):
    """Client for Anthropic Claude models."""

    def __init__(self, model: str = "claude-sonnet-4-20250514", **kwargs: Any) -> None:
        self.model = model
        self.config = kwargs

    async def generate(self, prompt: str, **kwargs: Any) -> str:
        raise NotImplementedError

    async def stream(self, prompt: str, **kwargs: Any) -> AsyncIterator[str]:
        raise NotImplementedError

    async def chat(self, messages: list[dict], **kwargs: Any) -> dict:
        raise NotImplementedError

    def count_tokens(self, text: str) -> int:
        raise NotImplementedError
