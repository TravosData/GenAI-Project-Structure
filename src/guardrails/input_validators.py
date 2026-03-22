"""Input sanitization and prompt injection detection."""


class InputValidator:
    """Validate and sanitize user inputs before they reach the LLM."""

    def __init__(self, config: dict | None = None) -> None:
        self.config = config or {}

    def sanitize(self, text: str) -> str:
        """Remove or escape potentially dangerous content from input."""
        raise NotImplementedError

    def detect_injection(self, text: str) -> bool:
        """Detect prompt injection attempts. Returns True if injection is suspected."""
        raise NotImplementedError

    def validate_length(self, text: str, max_tokens: int = 4096) -> bool:
        """Check that input does not exceed the maximum allowed token count."""
        raise NotImplementedError

    def validate(self, text: str) -> dict:
        """Run all validation checks and return a results summary."""
        raise NotImplementedError
