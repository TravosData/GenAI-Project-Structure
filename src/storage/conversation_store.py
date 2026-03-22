"""Chat history persistence."""

from typing import Any

from src.storage.base_store import BaseStore


class ConversationStore:
    """Store and retrieve conversation histories."""

    def __init__(self, backend: BaseStore | None = None) -> None:
        self.backend = backend

    async def save_message(self, conversation_id: str, role: str, content: str, metadata: dict | None = None) -> None:
        """Append a message to a conversation."""
        raise NotImplementedError

    async def get_history(self, conversation_id: str, limit: int | None = None) -> list[dict]:
        """Retrieve the message history for a conversation."""
        raise NotImplementedError

    async def clear_history(self, conversation_id: str) -> None:
        """Delete all messages in a conversation."""
        raise NotImplementedError

    async def list_conversations(self, user_id: str | None = None) -> list[str]:
        """List conversation IDs, optionally filtered by user."""
        raise NotImplementedError
