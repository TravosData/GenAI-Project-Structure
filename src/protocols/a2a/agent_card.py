"""Agent Card generator for A2A discovery at /.well-known/agent.json."""

from typing import Any


class AgentCard:
    """Build and manage the A2A Agent Card that advertises this agent's capabilities."""

    def __init__(self, name: str, description: str, url: str) -> None:
        self.name = name
        self.description = description
        self.url = url
        self.capabilities: list[str] = []
        self.auth_schemes: list[dict] = []
        self.skills: list[dict] = []

    def add_capability(self, capability: str) -> None:
        """Declare a supported capability (e.g., 'streaming', 'pushNotifications')."""
        self.capabilities.append(capability)

    def add_skill(self, name: str, description: str, input_modes: list[str] | None = None,
                  output_modes: list[str] | None = None) -> None:
        """Add a skill the agent can perform."""
        self.skills.append({
            "name": name,
            "description": description,
            "inputModes": input_modes or ["text"],
            "outputModes": output_modes or ["text"],
        })

    def add_auth(self, scheme: str, **kwargs: Any) -> None:
        """Add an authentication scheme (e.g., 'bearer', 'apiKey')."""
        self.auth_schemes.append({"scheme": scheme, **kwargs})

    def to_dict(self) -> dict:
        """Serialize to the A2A Agent Card JSON format."""
        return {
            "name": self.name,
            "description": self.description,
            "url": self.url,
            "capabilities": self.capabilities,
            "skills": self.skills,
            "authentication": self.auth_schemes if self.auth_schemes else None,
            "protocol": "a2a/1.0",
        }
