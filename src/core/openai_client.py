"""OpenAI / GPT client implementation."""

from typing import Any, AsyncIterator

from src.core.base_llm import BaseLLM


class OpenAIClient(BaseLLM):
    """Client for OpenAI GPT models."""

    def __init__(self, model: str = "gpt-4o", **kwargs: Any) -> None:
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
