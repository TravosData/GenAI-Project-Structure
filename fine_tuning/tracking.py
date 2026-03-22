"""Experiment tracking integration for fine-tuning runs."""

from typing import Any
from pathlib import Path


class ExperimentTracker:
    """Track fine-tuning experiments with metrics, parameters, and artifacts.

    Provides a backend-agnostic interface that can integrate with
    MLflow, Weights & Biases, or custom tracking systems.
    """

    def __init__(self, backend: str = "local", project: str = "genai-finetune") -> None:
        self.backend = backend
        self.project = project
        self._runs: list[dict] = []

    def start_run(self, run_name: str, config: dict[str, Any] | None = None) -> str:
        """Start a new experiment run. Returns the run ID."""
        raise NotImplementedError

    def log_params(self, run_id: str, params: dict[str, Any]) -> None:
        """Log hyperparameters (learning rate, epochs, LoRA rank, etc.)."""
        raise NotImplementedError

    def log_metrics(self, run_id: str, metrics: dict[str, float], step: int | None = None) -> None:
        """Log training metrics (loss, eval scores, etc.)."""
        raise NotImplementedError

    def log_artifact(self, run_id: str, artifact_path: str | Path, artifact_type: str = "model") -> None:
        """Log an artifact (adapter weights, training data snapshot, config)."""
        raise NotImplementedError

    def end_run(self, run_id: str, status: str = "completed") -> None:
        """Mark a run as completed or failed."""
        raise NotImplementedError

    def compare_runs(self, run_ids: list[str], metric: str = "eval_loss") -> list[dict]:
        """Compare metrics across multiple runs for selection."""
        raise NotImplementedError

    def get_best_run(self, metric: str = "eval_loss", minimize: bool = True) -> dict | None:
        """Find the best run by a given metric."""
        raise NotImplementedError

    def promote(self, run_id: str, stage: str = "staging") -> None:
        """Promote a run's model to a registry stage (staging -> production)."""
        raise NotImplementedError
