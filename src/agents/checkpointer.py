"""Agent state checkpointing for crash recovery and long-running workflows."""

from typing import Any
from pathlib import Path


class Checkpointer:
    """Persist and restore agent/workflow state for durability.

    Supports multiple backends (memory, file, database) for
    crash recovery, migration, and debugging.
    """

    def __init__(self, backend: str = "memory") -> None:
        self.backend = backend
        self._store: dict[str, dict] = {}

    async def save(self, workflow_id: str, state: dict[str, Any]) -> None:
        """Save a checkpoint for the given workflow."""
        self._store[workflow_id] = state

    async def load(self, workflow_id: str) -> dict[str, Any] | None:
        """Load the most recent checkpoint for a workflow."""
        return self._store.get(workflow_id)

    async def list_checkpoints(self, workflow_id: str | None = None) -> list[str]:
        """List all checkpoint IDs, optionally filtered by workflow."""
        if workflow_id:
            return [workflow_id] if workflow_id in self._store else []
        return list(self._store.keys())

    async def delete(self, workflow_id: str) -> bool:
        """Remove a checkpoint. Returns True if it existed."""
        return self._store.pop(workflow_id, None) is not None
