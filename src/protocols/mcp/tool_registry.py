"""MCP tool schema registry: manage, validate, and catalog tool definitions."""

from typing import Any, Callable


class ToolSchema:
    """Strict JSON schema definition for an MCP tool."""

    def __init__(self, name: str, description: str, parameters: dict[str, Any],
                 required: list[str] | None = None) -> None:
        self.name = name
        self.description = description
        self.parameters = parameters
        self.required = required or []

    def validate_args(self, args: dict[str, Any]) -> bool:
        """Validate arguments against the schema. Returns True if valid."""
        for field in self.required:
            if field not in args:
                return False
        return True

    def to_dict(self) -> dict:
        """Serialize to MCP-compatible JSON schema format."""
        return {
            "name": self.name,
            "description": self.description,
            "inputSchema": {
                "type": "object",
                "properties": self.parameters,
                "required": self.required,
            },
        }


class MCPToolRegistry:
    """Central catalog of tools available for MCP exposure."""

    def __init__(self) -> None:
        self._schemas: dict[str, ToolSchema] = {}
        self._handlers: dict[str, Callable] = {}

    def register(self, schema: ToolSchema, handler: Callable) -> None:
        """Register a tool with its schema and handler."""
        self._schemas[schema.name] = schema
        self._handlers[schema.name] = handler

    def get_schema(self, name: str) -> ToolSchema | None:
        """Look up a tool schema by name."""
        return self._schemas.get(name)

    def list_schemas(self) -> list[dict]:
        """List all registered tool schemas in MCP format."""
        return [s.to_dict() for s in self._schemas.values()]

    async def execute(self, name: str, args: dict[str, Any]) -> Any:
        """Validate args and execute a registered tool."""
        schema = self._schemas.get(name)
        if not schema:
            raise ValueError(f"Unknown tool: {name}")
        if not schema.validate_args(args):
            raise ValueError(f"Invalid arguments for tool {name}")
        handler = self._handlers[name]
        return await handler(**args) if callable(handler) else None
