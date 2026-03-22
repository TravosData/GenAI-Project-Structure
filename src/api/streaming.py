"""SSE and WebSocket streaming for real-time LLM responses."""

from typing import Any, AsyncIterator


class SSEStream:
    """Server-Sent Events stream for token-by-token responses."""

    async def stream_response(self, token_generator: AsyncIterator[str]) -> AsyncIterator[str]:
        """Wrap a token generator into SSE-formatted events."""
        async for token in token_generator:
            yield f"data: {token}\n\n"
        yield "data: [DONE]\n\n"


class WebSocketHandler:
    """WebSocket handler for bidirectional streaming."""

    async def handle_connection(self, websocket: Any) -> None:
        """Handle a WebSocket connection lifecycle."""
        raise NotImplementedError

    async def send_tokens(self, websocket: Any, token_generator: AsyncIterator[str]) -> None:
        """Stream tokens over a WebSocket connection."""
        raise NotImplementedError
