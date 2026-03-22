"""API middleware for auth, rate limiting, and request logging."""

from typing import Any, Callable


class AuthMiddleware:
    """Validate API keys or JWT tokens on incoming requests."""

    def __init__(self, config: dict | None = None) -> None:
        self.config = config or {}

    async def authenticate(self, request: Any) -> bool:
        """Validate the request's authentication credentials."""
        raise NotImplementedError


class RateLimiter:
    """Rate limiting middleware to prevent abuse."""

    def __init__(self, requests_per_minute: int = 60) -> None:
        self.requests_per_minute = requests_per_minute

    async def check(self, client_id: str) -> bool:
        """Check if the client has exceeded their rate limit."""
        raise NotImplementedError


class RequestLogger:
    """Log incoming requests and outgoing responses for observability."""

    async def log_request(self, request: Any) -> None:
        """Log an incoming request."""
        raise NotImplementedError

    async def log_response(self, response: Any, duration_ms: float) -> None:
        """Log an outgoing response with latency."""
        raise NotImplementedError
