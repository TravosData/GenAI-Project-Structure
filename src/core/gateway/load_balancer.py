"""Load balancer to distribute requests across LLM endpoints."""

from typing import Any

from src.core.base_llm import BaseLLM


class LoadBalancer:
    """Distribute requests across multiple endpoints using configurable strategies."""

    def __init__(self, strategy: str = "round_robin") -> None:
        self.strategy = strategy
        self.endpoints: list[BaseLLM] = []
        self._index = 0

    def add_endpoint(self, client: BaseLLM) -> None:
        """Register an endpoint for load balancing."""
        self.endpoints.append(client)

    def next(self) -> BaseLLM:
        """Return the next endpoint based on the balancing strategy."""
        if not self.endpoints:
            raise RuntimeError("No endpoints registered")
        if self.strategy == "round_robin":
            client = self.endpoints[self._index % len(self.endpoints)]
            self._index += 1
            return client
        raise ValueError(f"Unknown strategy: {self.strategy}")
