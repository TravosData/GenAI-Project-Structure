"""MCP Server: expose tools, resources, and prompts to LLM hosts via JSON-RPC."""

from typing import Any, Callable


class MCPServer:
    """Serve tools, read-only resources, and prompt templates over the MCP protocol.

    Implements the Host <-> Client <-> Server architecture where this class
    acts as the Server, exposing capabilities to any MCP-compatible host (IDEs, agents, apps).
    """

    def __init__(self, name: str, version: str = "1.0.0") -> None:
        self.name = name
        self.version = version
        self._tools: dict[str, dict] = {}
        self._resources: dict[str, dict] = {}
        self._prompts: dict[str, dict] = {}

    def register_tool(self, name: str, handler: Callable, schema: dict[str, Any] | None = None,
                      description: str = "") -> None:
        """Register a tool with its JSON schema and handler function."""
        self._tools[name] = {"handler": handler, "schema": schema or {}, "description": description}

    def register_resource(self, uri: str, loader: Callable, mime_type: str = "text/plain",
                          description: str = "") -> None:
        """Register a read-only resource accessible by URI."""
        self._resources[uri] = {"loader": loader, "mime_type": mime_type, "description": description}

    def register_prompt(self, name: str, template: str, arguments: list[dict] | None = None) -> None:
        """Register a prompt template with typed arguments."""
        self._prompts[name] = {"template": template, "arguments": arguments or []}

    async def handle_request(self, method: str, params: dict[str, Any]) -> dict:
        """Handle an incoming JSON-RPC request."""
        raise NotImplementedError

    def list_tools(self) -> list[dict]:
        """List all registered tools with their schemas."""
        return [{"name": k, **{i: v[i] for i in ("schema", "description")}} for k, v in self._tools.items()]

    def list_resources(self) -> list[dict]:
        """List all registered resources."""
        return [{"uri": k, **{i: v[i] for i in ("mime_type", "description")}} for k, v in self._resources.items()]

    async def start(self, transport: str = "stdio") -> None:
        """Start the MCP server on the specified transport (stdio, sse, streamable-http)."""
        raise NotImplementedError
