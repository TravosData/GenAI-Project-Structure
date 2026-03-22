"""Circuit breaker to isolate degraded LLM providers."""

from enum import Enum


class CircuitState(Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitBreaker:
    """Prevent cascading failures by temporarily disabling unhealthy providers."""

    def __init__(self, failure_threshold: int = 5, recovery_timeout: float = 60.0) -> None:
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.state = CircuitState.CLOSED
        self.failure_count = 0

    def record_success(self) -> None:
        """Record a successful call and reset failure count."""
        self.failure_count = 0
        self.state = CircuitState.CLOSED

    def record_failure(self) -> None:
        """Record a failed call and trip the breaker if threshold is reached."""
        self.failure_count += 1
        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN

    def is_available(self) -> bool:
        """Check whether the provider is available for requests."""
        return self.state != CircuitState.OPEN
