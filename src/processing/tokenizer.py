"""Token counting utilities for cost estimation and limit checks."""


class Tokenizer:
    """Count tokens across different model providers."""

    def __init__(self, model: str = "gpt-4o") -> None:
        self.model = model

    def count(self, text: str) -> int:
        """Count tokens for the given text using the configured model's tokenizer."""
        raise NotImplementedError

    def truncate(self, text: str, max_tokens: int) -> str:
        """Truncate text to fit within a token limit."""
        raise NotImplementedError

    def estimate_cost(self, text: str, price_per_1k: float = 0.01) -> float:
        """Estimate the cost of processing this text."""
        raise NotImplementedError
