"""A2A Client: discover and delegate tasks to external agents."""

from typing import Any, AsyncIterator


class A2AClient:
    """Discover external agents via Agent Cards and delegate tasks to them.

    Supports both synchronous (poll) and streaming (SSE) task monitoring.
    """

    def __init__(self, agent_url: str | None = None) -> None:
        self.agent_url = agent_url
        self._agent_card: dict | None = None

    async def discover(self, url: str) -> dict:
        """Fetch the Agent Card from /.well-known/agent.json."""
        raise NotImplementedError

    async def submit_task(self, message: str, metadata: dict | None = None) -> str:
        """Submit a task to the remote agent. Returns the task ID."""
        raise NotImplementedError

    async def get_status(self, task_id: str) -> dict:
        """Poll for task status and artifacts."""
        raise NotImplementedError

    async def stream_task(self, message: str) -> AsyncIterator[dict]:
        """Submit a task and stream updates via SSE."""
        raise NotImplementedError

    async def cancel_task(self, task_id: str) -> bool:
        """Request cancellation of a running task."""
        raise NotImplementedError
