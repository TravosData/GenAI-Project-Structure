"""Offline evaluation runner.

Runs golden test cases against the current model/prompt configuration
and reports metrics (accuracy, relevance, faithfulness, etc.).

Usage:
    python evaluation/offline/run_eval.py
    python evaluation/offline/run_eval.py --dataset evaluation/offline/datasets/qa_golden.json
    python evaluation/offline/run_eval.py --gate   # run with CI/CD quality gate
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))


def run_evaluation(dataset: str | None = None) -> dict[str, float]:
    """Run the evaluation suite and return metrics.

    Implement your evaluation pipeline here:
      1. Load golden dataset    -> evaluation/offline/datasets/
      2. Run inference          -> src/core/ + src/prompts/
      3. Score with metrics     -> evaluation/offline/metrics/
      4. (Optional) LLM judge  -> evaluation/offline/judges/
      5. Return metric dict
    """
    print("[eval] Running evaluation suite...")
    if dataset:
        print(f"[eval] Dataset: {dataset}")

    metrics: dict[str, float] = {
        "faithfulness": 0.0,
        "relevance": 0.0,
        "avg_cost_per_query": 0.0,
        "toxicity_rate": 0.0,
        "latency_p95": 0.0,
    }
    print("[eval] Evaluation complete. Implement run_evaluation() to populate real metrics.")
    return metrics


def run_gate(metrics: dict[str, float]) -> bool:
    """Apply CI/CD quality gate to evaluation metrics."""
    from evaluation.offline.eval_gate import EvalGate, GateThreshold

    gate = EvalGate()
    gate.add_threshold(GateThreshold("faithfulness", "gte", 0.85))
    gate.add_threshold(GateThreshold("relevance", "gte", 0.80))
    gate.add_threshold(GateThreshold("avg_cost_per_query", "lte", 0.05))
    gate.add_threshold(GateThreshold("toxicity_rate", "lte", 0.01))

    results = gate.evaluate(metrics)
    print(gate.summary(results))
    return gate.should_deploy(results)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run offline evaluation")
    parser.add_argument("--dataset", type=str, default=None, help="Path to eval dataset")
    parser.add_argument("--gate", action="store_true", help="Apply CI/CD quality gate after evaluation")
    args = parser.parse_args()

    metrics = run_evaluation(args.dataset)

    if args.gate:
        deploy = run_gate(metrics)
        if not deploy:
            print("\n[eval-gate] BLOCKED: deployment rejected by quality gate.")
            sys.exit(1)
        print("\n[eval-gate] PASSED: deployment approved.")
    else:
        for name, value in metrics.items():
            print(f"  {name}: {value:.4f}")


if __name__ == "__main__":
    main()
