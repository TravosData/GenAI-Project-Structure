"""Abstract base class for all LLM clients."""

from abc import ABC, abstractmethod
from typing import Any, AsyncIterator


class BaseLLM(ABC):
    """Provider-agnostic interface for language model interactions."""

    @abstractmethod
    async def generate(self, prompt: str, **kwargs: Any) -> str:
        """Generate a completion for the given prompt."""
        ...

    @abstractmethod
    async def stream(self, prompt: str, **kwargs: Any) -> AsyncIterator[str]:
        """Stream a completion token by token."""
        ...

    @abstractmethod
    async def chat(self, messages: list[dict], **kwargs: Any) -> dict:
        """Send a chat-style conversation and return the response."""
        ...

    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """Count tokens for the given text using this provider's tokenizer."""
        ...
