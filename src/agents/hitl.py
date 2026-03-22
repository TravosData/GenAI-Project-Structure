"""Human-in-the-loop hooks for agent workflows."""

from typing import Any, Callable
from enum import Enum


class ApprovalStatus(Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    TIMEOUT = "timeout"


class ApprovalRequest:
    """A request for human review before an agent action proceeds."""

    def __init__(self, request_id: str, action: str, context: dict[str, Any],
                 risk_level: str = "medium") -> None:
        self.request_id = request_id
        self.action = action
        self.context = context
        self.risk_level = risk_level
        self.status = ApprovalStatus.PENDING
        self.reviewer: str | None = None
        self.notes: str = ""


class HITLManager:
    """Manage human-in-the-loop review for high-risk agent actions.

    Supports:
    - Confidence-based auto-escalation
    - Risk-tiered approval requirements
    - Timeout with configurable fallback (block or allow)
    - Kill switches for dangerous operations
    """

    def __init__(self, auto_approve_threshold: float = 0.95,
                 timeout_seconds: int = 300,
                 timeout_action: str = "block") -> None:
        self.auto_approve_threshold = auto_approve_threshold
        self.timeout_seconds = timeout_seconds
        self.timeout_action = timeout_action
        self._pending: dict[str, ApprovalRequest] = {}
        self._kill_switch_active = False

    def activate_kill_switch(self) -> None:
        """Emergency stop: block all agent actions requiring approval."""
        self._kill_switch_active = True

    def deactivate_kill_switch(self) -> None:
        """Resume normal approval flow."""
        self._kill_switch_active = False

    def should_escalate(self, confidence: float, risk_level: str = "medium") -> bool:
        """Determine if an action needs human review based on confidence and risk."""
        if self._kill_switch_active:
            return True
        if risk_level == "critical":
            return True
        if risk_level == "high" and confidence < 0.99:
            return True
        return confidence < self.auto_approve_threshold

    async def request_approval(self, request: ApprovalRequest) -> ApprovalStatus:
        """Submit an action for human review. Blocks until approved, rejected, or timeout."""
        if self._kill_switch_active:
            request.status = ApprovalStatus.REJECTED
            return ApprovalStatus.REJECTED
        self._pending[request.request_id] = request
        raise NotImplementedError("Implement with your notification/queue system")

    async def submit_review(self, request_id: str, approved: bool, reviewer: str = "",
                            notes: str = "") -> None:
        """Submit a human review decision."""
        request = self._pending.get(request_id)
        if not request:
            raise ValueError(f"Unknown request: {request_id}")
        request.status = ApprovalStatus.APPROVED if approved else ApprovalStatus.REJECTED
        request.reviewer = reviewer
        request.notes = notes

    def get_pending(self) -> list[ApprovalRequest]:
        """List all actions waiting for human review."""
        return [r for r in self._pending.values() if r.status == ApprovalStatus.PENDING]
