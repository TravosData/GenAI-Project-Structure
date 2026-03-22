"""Base agent class for all agent implementations."""

from abc import ABC, abstractmethod
from typing import Any


class BaseAgent(ABC):
    """Abstract base class defining the agent interface."""

    def __init__(self, name: str, model: str = "default", tools: list | None = None) -> None:
        self.name = name
        self.model = model
        self.tools = tools or []

    @abstractmethod
    async def run(self, task: str, **kwargs: Any) -> str:
        """Execute the agent's task and return the result."""
        ...

    @abstractmethod
    async def plan(self, task: str) -> list[str]:
        """Decompose a task into sub-steps."""
        ...

    def available_tools(self) -> list[str]:
        """List tool names available to this agent."""
        return [t if isinstance(t, str) else t.__name__ for t in self.tools]
