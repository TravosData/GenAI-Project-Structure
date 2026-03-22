"""Hash-based exact match cache for LLM responses."""

from typing import Any


class ExactCache:
    """Cache LLM responses using exact hash matching on prompts."""

    def __init__(self, backend: str = "memory", ttl: int = 3600) -> None:
        self.backend = backend
        self.ttl = ttl
        self._store: dict[str, Any] = {}

    def get(self, key: str) -> Any | None:
        """Retrieve a cached response by exact prompt hash."""
        return self._store.get(key)

    def set(self, key: str, value: Any) -> None:
        """Store a response in the cache."""
        self._store[key] = value

    def invalidate(self, key: str) -> None:
        """Remove a specific entry from the cache."""
        self._store.pop(key, None)

    def clear(self) -> None:
        """Clear all cached entries."""
        self._store.clear()
