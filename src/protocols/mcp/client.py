"""MCP Client: connect to MCP servers and invoke their tools/resources."""

from typing import Any


class MCPClient:
    """Connect to an MCP server and invoke tools, read resources, or use prompts.

    Acts as the Client in the Host <-> Client <-> Server architecture,
    enabling agents to discover and use tools from any MCP-compatible server.
    """

    def __init__(self, server_url: str | None = None, transport: str = "stdio") -> None:
        self.server_url = server_url
        self.transport = transport
        self._connected = False

    async def connect(self) -> None:
        """Establish connection to the MCP server."""
        raise NotImplementedError

    async def disconnect(self) -> None:
        """Close the connection."""
        raise NotImplementedError

    async def list_tools(self) -> list[dict]:
        """Discover available tools from the connected server."""
        raise NotImplementedError

    async def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> Any:
        """Invoke a tool on the connected server."""
        raise NotImplementedError

    async def read_resource(self, uri: str) -> Any:
        """Read a resource from the connected server."""
        raise NotImplementedError

    async def get_prompt(self, name: str, arguments: dict[str, Any] | None = None) -> str:
        """Retrieve and render a prompt template from the server."""
        raise NotImplementedError
