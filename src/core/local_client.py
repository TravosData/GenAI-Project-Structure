"""Local model client for Ollama, vLLM, and other self-hosted models."""

from typing import Any, AsyncIterator

from src.core.base_llm import BaseLLM


class LocalClient(BaseLLM):
    """Client for locally hosted models (Ollama, vLLM, llama.cpp)."""

    def __init__(self, model: str = "llama3", base_url: str = "http://localhost:11434", **kwargs: Any) -> None:
        self.model = model
        self.base_url = base_url
        self.config = kwargs

    async def generate(self, prompt: str, **kwargs: Any) -> str:
        raise NotImplementedError

    async def stream(self, prompt: str, **kwargs: Any) -> AsyncIterator[str]:
        raise NotImplementedError

    async def chat(self, messages: list[dict], **kwargs: Any) -> dict:
        raise NotImplementedError

    def count_tokens(self, text: str) -> int:
        raise NotImplementedError
