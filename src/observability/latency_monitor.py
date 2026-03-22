"""P50/P95/P99 latency tracking for LLM calls."""

import time
from typing import Any


class LatencyMonitor:
    """Track and report latency percentiles for LLM requests."""

    def __init__(self) -> None:
        self._latencies: list[float] = []

    def record(self, duration_ms: float, metadata: dict | None = None) -> None:
        """Record a request's latency in milliseconds."""
        self._latencies.append(duration_ms)

    def percentile(self, p: float) -> float:
        """Calculate a latency percentile (e.g. 50, 95, 99)."""
        if not self._latencies:
            return 0.0
        sorted_vals = sorted(self._latencies)
        idx = int(len(sorted_vals) * p / 100)
        return sorted_vals[min(idx, len(sorted_vals) - 1)]

    def summary(self) -> dict[str, float]:
        """Return P50, P95, P99, and mean latencies."""
        return {
            "p50": self.percentile(50),
            "p95": self.percentile(95),
            "p99": self.percentile(99),
            "mean": sum(self._latencies) / len(self._latencies) if self._latencies else 0.0,
        }
