"""Output format checks and toxicity filtering."""

from typing import Any


class OutputValidator:
    """Validate LLM outputs for format correctness and content safety."""

    def __init__(self, config: dict | None = None) -> None:
        self.config = config or {}

    def validate_format(self, output: str, expected_schema: dict | None = None) -> bool:
        """Check that output conforms to the expected format (JSON, markdown, etc.)."""
        raise NotImplementedError

    def check_toxicity(self, output: str) -> dict[str, Any]:
        """Score output for toxicity. Returns category scores."""
        raise NotImplementedError

    def check_hallucination(self, output: str, sources: list[str] | None = None) -> float:
        """Estimate hallucination risk given source documents. Returns a 0-1 score."""
        raise NotImplementedError

    def validate(self, output: str, **kwargs: Any) -> dict:
        """Run all output validation checks and return a results summary."""
        raise NotImplementedError
