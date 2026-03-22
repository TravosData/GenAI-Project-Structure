"""Abstract storage interface."""

from abc import ABC, abstractmethod
from typing import Any


class BaseStore(ABC):
    """Provider-agnostic interface for persistence."""

    @abstractmethod
    async def get(self, key: str) -> Any | None:
        """Retrieve a value by key."""
        ...

    @abstractmethod
    async def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        """Store a value with an optional TTL in seconds."""
        ...

    @abstractmethod
    async def delete(self, key: str) -> bool:
        """Delete a value by key. Returns True if the key existed."""
        ...

    @abstractmethod
    async def exists(self, key: str) -> bool:
        """Check if a key exists."""
        ...
