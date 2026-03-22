"""TTL and versioned cache invalidation strategies."""

from typing import Any


class CacheInvalidator:
    """Manage cache invalidation via TTL expiry and prompt version changes."""

    def __init__(self, default_ttl: int = 3600) -> None:
        self.default_ttl = default_ttl

    def is_expired(self, entry: dict[str, Any]) -> bool:
        """Check whether a cache entry has exceeded its TTL."""
        raise NotImplementedError

    def invalidate_by_version(self, prompt_name: str, version: str) -> int:
        """Invalidate all cache entries tied to a specific prompt version. Returns count removed."""
        raise NotImplementedError

    def invalidate_by_tag(self, tag: str) -> int:
        """Invalidate all cache entries matching a tag. Returns count removed."""
        raise NotImplementedError
