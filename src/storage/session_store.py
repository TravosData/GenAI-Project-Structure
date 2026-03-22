"""User session state management."""

from typing import Any

from src.storage.base_store import BaseStore


class SessionStore:
    """Manage ephemeral user session state."""

    def __init__(self, backend: BaseStore | None = None, default_ttl: int = 3600) -> None:
        self.backend = backend
        self.default_ttl = default_ttl

    async def create_session(self, user_id: str, data: dict | None = None) -> str:
        """Create a new session and return its ID."""
        raise NotImplementedError

    async def get_session(self, session_id: str) -> dict | None:
        """Retrieve session data by ID."""
        raise NotImplementedError

    async def update_session(self, session_id: str, data: dict) -> None:
        """Update session data."""
        raise NotImplementedError

    async def destroy_session(self, session_id: str) -> None:
        """Remove a session."""
        raise NotImplementedError
