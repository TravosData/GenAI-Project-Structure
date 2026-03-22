"""Build fine-tuning datasets from production feedback."""

from typing import Any
from pathlib import Path


class DatasetBuilder:
    """Convert production interactions and feedback into training datasets."""

    def __init__(self, output_dir: str | Path = "data/processed") -> None:
        self.output_dir = Path(output_dir)

    def add_example(self, prompt: str, response: str, rating: str, metadata: dict | None = None) -> None:
        """Add a rated interaction as a potential training example."""
        raise NotImplementedError

    def filter_quality(self, min_rating: str = "thumbs_up") -> list[dict]:
        """Filter examples by minimum quality threshold."""
        raise NotImplementedError

    def export(self, format: str = "jsonl", filename: str = "training_data") -> Path:
        """Export the curated dataset to a file."""
        raise NotImplementedError
