"""Provider-level prefix caching for repeated prompt prefixes."""

from typing import Any


class PromptCache:
    """Leverage provider-side prefix caching to reduce latency and cost on shared prompt prefixes."""

    def __init__(self, enabled: bool = True) -> None:
        self.enabled = enabled

    def get_cache_key(self, messages: list[dict]) -> str:
        """Generate a cache key from the stable prefix of a message sequence."""
        raise NotImplementedError

    def should_cache(self, messages: list[dict]) -> bool:
        """Determine if this prompt benefits from prefix caching."""
        raise NotImplementedError

    def get_cached_prefix_length(self, messages: list[dict]) -> int:
        """Return the number of tokens that can be served from cache."""
        raise NotImplementedError
