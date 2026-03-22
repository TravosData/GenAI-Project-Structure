"""A2A Server: accept tasks from external agents via HTTP + JSON-RPC 2.0."""

from typing import Any


class A2ATask:
    """Represents an A2A task with its lifecycle (submitted -> working -> completed/failed)."""

    def __init__(self, task_id: str, message: str, sender: str = "") -> None:
        self.task_id = task_id
        self.message = message
        self.sender = sender
        self.status = "submitted"
        self.artifacts: list[dict] = []
        self.history: list[dict] = []

    def update_status(self, status: str) -> None:
        """Transition the task to a new status."""
        valid = {"submitted", "working", "input-required", "completed", "failed", "canceled"}
        if status not in valid:
            raise ValueError(f"Invalid status: {status}. Must be one of {valid}")
        self.status = status

    def add_artifact(self, content: str, mime_type: str = "text/plain") -> None:
        """Attach an output artifact to the task."""
        self.artifacts.append({"content": content, "mime_type": mime_type})


class A2AServer:
    """Serve agent capabilities to other agents over the A2A protocol.

    Exposes an Agent Card at /.well-known/agent.json and handles
    task submission, status queries, and streaming via SSE.
    """

    def __init__(self, agent_name: str, description: str, capabilities: list[str] | None = None) -> None:
        self.agent_name = agent_name
        self.description = description
        self.capabilities = capabilities or []
        self._tasks: dict[str, A2ATask] = {}

    async def handle_task(self, task: A2ATask) -> A2ATask:
        """Process an incoming task. Override in subclasses."""
        raise NotImplementedError

    async def get_task_status(self, task_id: str) -> dict:
        """Return current status and artifacts for a task."""
        task = self._tasks.get(task_id)
        if not task:
            raise ValueError(f"Unknown task: {task_id}")
        return {"task_id": task.task_id, "status": task.status, "artifacts": task.artifacts}

    def get_agent_card(self) -> dict:
        """Generate the Agent Card for /.well-known/agent.json discovery."""
        return {
            "name": self.agent_name,
            "description": self.description,
            "capabilities": self.capabilities,
            "protocol": "a2a/1.0",
            "endpoints": {"task": "/a2a/task", "status": "/a2a/task/{id}"},
        }

    async def start(self, host: str = "0.0.0.0", port: int = 8001) -> None:
        """Start the A2A server."""
        raise NotImplementedError
