"""Distributed tracing with OpenTelemetry."""

from typing import Any


class Tracer:
    """Instrument LLM calls with distributed tracing spans."""

    def __init__(self, service_name: str = "genai-app", exporter: str = "console") -> None:
        self.service_name = service_name
        self.exporter = exporter

    def start_span(self, name: str, attributes: dict[str, Any] | None = None) -> Any:
        """Start a new trace span."""
        raise NotImplementedError

    def end_span(self, span: Any) -> None:
        """End an active span."""
        raise NotImplementedError

    def add_event(self, span: Any, name: str, attributes: dict[str, Any] | None = None) -> None:
        """Add an event to an active span."""
        raise NotImplementedError
