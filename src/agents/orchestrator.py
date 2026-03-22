"""Multi-agent coordination and orchestration."""

from typing import Any

from src.agents.base_agent import BaseAgent


class Orchestrator:
    """Coordinate multiple agents to complete complex workflows."""

    def __init__(self, agents: dict[str, BaseAgent] | None = None) -> None:
        self.agents = agents or {}

    def register(self, name: str, agent: BaseAgent) -> None:
        """Register an agent by name."""
        self.agents[name] = agent

    async def run_workflow(self, workflow: list[dict[str, Any]]) -> list[dict]:
        """Execute a multi-step workflow across agents."""
        raise NotImplementedError

    async def delegate(self, agent_name: str, task: str, **kwargs: Any) -> str:
        """Delegate a task to a specific agent."""
        if agent_name not in self.agents:
            raise ValueError(f"Unknown agent: {agent_name}")
        return await self.agents[agent_name].run(task, **kwargs)
