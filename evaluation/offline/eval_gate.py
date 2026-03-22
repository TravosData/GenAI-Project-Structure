"""CI/CD evaluation gate: block deployment when quality, cost, or safety thresholds fail."""

from typing import Any
from dataclasses import dataclass, field


@dataclass
class GateThreshold:
    metric: str
    operator: str  # "gte", "lte", "gt", "lt"
    value: float
    severity: str = "error"  # "error" blocks, "warning" logs


@dataclass
class GateResult:
    passed: bool
    metric: str
    actual: float
    threshold: float
    operator: str
    severity: str


class EvalGate:
    """Automated quality gate for CI/CD pipelines.

    Runs evaluation suites and blocks deployment if quality, cost, latency,
    or safety metrics fall below configured thresholds.

    Usage in CI:
        gate = EvalGate()
        gate.add_threshold(GateThreshold("faithfulness", "gte", 0.85))
        gate.add_threshold(GateThreshold("avg_cost_per_query", "lte", 0.05))
        gate.add_threshold(GateThreshold("toxicity_rate", "lte", 0.01, severity="error"))
        results = await gate.run(eval_results)
        if not gate.should_deploy(results):
            sys.exit(1)
    """

    def __init__(self, fail_on_warning: bool = False) -> None:
        self.thresholds: list[GateThreshold] = []
        self.fail_on_warning = fail_on_warning

    def add_threshold(self, threshold: GateThreshold) -> None:
        """Add a quality/cost/safety threshold."""
        self.thresholds.append(threshold)

    def evaluate(self, metrics: dict[str, float]) -> list[GateResult]:
        """Evaluate metrics against all thresholds."""
        results = []
        for t in self.thresholds:
            actual = metrics.get(t.metric, 0.0)
            ops = {"gte": actual >= t.value, "lte": actual <= t.value,
                   "gt": actual > t.value, "lt": actual < t.value}
            passed = ops.get(t.operator, False)
            results.append(GateResult(
                passed=passed, metric=t.metric, actual=actual,
                threshold=t.value, operator=t.operator, severity=t.severity,
            ))
        return results

    def should_deploy(self, results: list[GateResult]) -> bool:
        """Determine if deployment should proceed based on gate results."""
        for r in results:
            if not r.passed and r.severity == "error":
                return False
            if not r.passed and r.severity == "warning" and self.fail_on_warning:
                return False
        return True

    async def run(self, eval_results: dict[str, float]) -> list[GateResult]:
        """Run the gate and return detailed results."""
        return self.evaluate(eval_results)

    def summary(self, results: list[GateResult]) -> str:
        """Generate a human-readable summary of gate results."""
        lines = []
        for r in results:
            status = "PASS" if r.passed else f"FAIL ({r.severity})"
            lines.append(f"  [{status}] {r.metric}: {r.actual:.4f} {r.operator} {r.threshold:.4f}")
        all_pass = all(r.passed for r in results)
        header = "GATE PASSED" if all_pass else "GATE FAILED"
        return f"{header}\n" + "\n".join(lines)
