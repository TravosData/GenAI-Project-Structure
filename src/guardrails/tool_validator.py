"""Tool security: allowlists, argument validation, risk tiers, and kill switches."""

from typing import Any, Callable
from enum import Enum


class RiskTier(Enum):
    """Risk classification for agent tools."""
    READ_ONLY = "read_only"       # No side effects
    LOW = "low"                    # Reversible actions
    MEDIUM = "medium"              # Actions with limited blast radius
    HIGH = "high"                  # Significant side effects
    CRITICAL = "critical"          # Destructive/irreversible actions — always require approval


class ToolPolicy:
    """Security policy for a single tool."""

    def __init__(self, name: str, risk_tier: RiskTier = RiskTier.MEDIUM,
                 allowed_args: dict[str, type] | None = None,
                 max_calls_per_session: int | None = None,
                 requires_approval: bool = False) -> None:
        self.name = name
        self.risk_tier = risk_tier
        self.allowed_args = allowed_args
        self.max_calls_per_session = max_calls_per_session
        self.requires_approval = requires_approval or risk_tier == RiskTier.CRITICAL


class ToolValidator:
    """Validate and enforce security policies on agent tool usage.

    Defends against OWASP LLM07 (Insecure Plugin Design) and
    LLM08 (Excessive Agency) by enforcing:
    - Tool allowlists (only registered tools can execute)
    - Argument validation per tool
    - Risk-tiered approval requirements
    - Rate limits per session
    - Global kill switch
    """

    def __init__(self) -> None:
        self._policies: dict[str, ToolPolicy] = {}
        self._call_counts: dict[str, dict[str, int]] = {}
        self._kill_switch = False

    def register_tool(self, policy: ToolPolicy) -> None:
        """Register a tool with its security policy."""
        self._policies[policy.name] = policy

    def activate_kill_switch(self) -> None:
        """Emergency: block all tool execution."""
        self._kill_switch = True

    def deactivate_kill_switch(self) -> None:
        """Resume normal tool execution."""
        self._kill_switch = False

    def validate(self, tool_name: str, args: dict[str, Any], session_id: str = "") -> dict:
        """Validate a tool call against policies. Returns validation result.

        Returns:
            {"allowed": bool, "reason": str, "requires_approval": bool}
        """
        if self._kill_switch:
            return {"allowed": False, "reason": "Kill switch active", "requires_approval": False}

        policy = self._policies.get(tool_name)
        if not policy:
            return {"allowed": False, "reason": f"Tool '{tool_name}' not in allowlist",
                    "requires_approval": False}

        if policy.max_calls_per_session and session_id:
            count = self._call_counts.get(session_id, {}).get(tool_name, 0)
            if count >= policy.max_calls_per_session:
                return {"allowed": False, "reason": f"Rate limit exceeded ({count}/{policy.max_calls_per_session})",
                        "requires_approval": False}

        if policy.allowed_args:
            for key, expected_type in policy.allowed_args.items():
                if key in args and not isinstance(args[key], expected_type):
                    return {"allowed": False,
                            "reason": f"Arg '{key}' must be {expected_type.__name__}",
                            "requires_approval": False}

        return {"allowed": True, "reason": "ok", "requires_approval": policy.requires_approval}

    def record_call(self, tool_name: str, session_id: str) -> None:
        """Record a tool invocation for rate limiting."""
        if session_id not in self._call_counts:
            self._call_counts[session_id] = {}
        self._call_counts[session_id][tool_name] = self._call_counts[session_id].get(tool_name, 0) + 1

    def get_tools_by_risk(self, risk_tier: RiskTier) -> list[str]:
        """List all tools at a given risk tier."""
        return [name for name, p in self._policies.items() if p.risk_tier == risk_tier]
