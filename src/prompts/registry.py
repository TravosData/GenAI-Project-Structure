"""Prompt loader and version registry."""

from pathlib import Path
from typing import Any


class PromptRegistry:
    """Load, cache, and version-manage prompt templates."""

    def __init__(self, templates_dir: str | Path = "src/prompts/templates") -> None:
        self.templates_dir = Path(templates_dir)
        self._cache: dict[str, str] = {}

    def load(self, name: str, version: str = "latest") -> str:
        """Load a prompt template by name and version."""
        raise NotImplementedError

    def render(self, name: str, variables: dict[str, Any] | None = None, **kwargs: Any) -> str:
        """Load and render a template with the given variables."""
        raise NotImplementedError

    def list_templates(self) -> list[str]:
        """List all available prompt template names."""
        raise NotImplementedError
