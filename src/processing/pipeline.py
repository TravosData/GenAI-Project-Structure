"""Multi-stage data processing workflow orchestrator."""

from typing import Any, Callable


class Pipeline:
    """Chain processing stages into a configurable pipeline."""

    def __init__(self, name: str = "default") -> None:
        self.name = name
        self.stages: list[Callable] = []

    def add_stage(self, stage: Callable, name: str | None = None) -> "Pipeline":
        """Add a processing stage to the pipeline. Returns self for chaining."""
        self.stages.append(stage)
        return self

    async def run(self, data: Any) -> Any:
        """Execute all stages in sequence, passing output of each to the next."""
        result = data
        for stage in self.stages:
            result = await stage(result) if callable(stage) else result
        return result

    def describe(self) -> list[str]:
        """List the names of all stages in order."""
        return [getattr(s, "__name__", str(s)) for s in self.stages]
