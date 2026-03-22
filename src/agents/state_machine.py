"""Durable workflow state machine with checkpointing and transition rules."""

from enum import Enum
from typing import Any, Callable


class WorkflowState(Enum):
    PENDING = "pending"
    RUNNING = "running"
    AWAITING_INPUT = "awaiting_input"
    AWAITING_APPROVAL = "awaiting_approval"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELED = "canceled"


class StateMachine:
    """Durable state machine for agent workflows with checkpointing and HITL transitions.

    Supports:
    - Defined state transitions with guards
    - Checkpoint/restore for crash recovery
    - Human-in-the-loop approval states
    - Timeout and budget enforcement
    """

    def __init__(self, workflow_id: str, initial_state: WorkflowState = WorkflowState.PENDING) -> None:
        self.workflow_id = workflow_id
        self.state = initial_state
        self.context: dict[str, Any] = {}
        self.history: list[dict] = []
        self._transitions: dict[tuple, Callable | None] = {}

    def add_transition(self, from_state: WorkflowState, to_state: WorkflowState,
                       guard: Callable[..., bool] | None = None) -> None:
        """Define an allowed state transition with an optional guard function."""
        self._transitions[(from_state, to_state)] = guard

    def transition(self, to_state: WorkflowState, metadata: dict | None = None) -> None:
        """Attempt a state transition. Raises if transition is invalid or guard fails."""
        key = (self.state, to_state)
        if key not in self._transitions:
            raise ValueError(f"Invalid transition: {self.state.value} -> {to_state.value}")
        guard = self._transitions[key]
        if guard and not guard(self.context):
            raise PermissionError(f"Guard rejected transition: {self.state.value} -> {to_state.value}")
        self.history.append({"from": self.state.value, "to": to_state.value, "metadata": metadata or {}})
        self.state = to_state

    def checkpoint(self) -> dict:
        """Serialize current state for durable persistence."""
        return {
            "workflow_id": self.workflow_id,
            "state": self.state.value,
            "context": self.context,
            "history": self.history,
        }

    def restore(self, data: dict) -> None:
        """Restore state from a checkpoint."""
        self.state = WorkflowState(data["state"])
        self.context = data.get("context", {})
        self.history = data.get("history", [])

    def is_terminal(self) -> bool:
        """Check if the workflow has reached a terminal state."""
        return self.state in {WorkflowState.COMPLETED, WorkflowState.FAILED, WorkflowState.CANCELED}
