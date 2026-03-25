from __future__ import annotations

import os
from dataclasses import dataclass
from fnmatch import fnmatch
from typing import Any, Iterable, Literal

from loguru import logger

RiskLevel = Literal["low", "high"]


@dataclass
class ActionPolicyDecision:
    allowed: bool
    code: str
    reason: str
    requires_confirmation: bool = False
    risk_level: RiskLevel = "low"


class ActionPolicy:
    """Centralized safety policy for action and tool execution."""

    HIGH_RISK_KEYWORDS = (
        "mouse",
        "click",
        "keyboard",
        "type",
        "press",
        "shell",
        "exec",
        "command",
        "file",
        "write",
        "delete",
        "remove",
        "navigate",
        "browser",
    )

    def __init__(
        self,
        *,
        allowed_servers: Iterable[str] | None = None,
        allowed_tool_patterns: Iterable[str] | None = None,
        denied_tool_patterns: Iterable[str] | None = None,
        enabled: bool = True,
    ) -> None:
        self.enabled = enabled
        self.allowed_servers = {
            server.strip()
            for server in (allowed_servers or [])
            if isinstance(server, str) and server.strip()
        }
        self.allowed_tool_patterns = {
            pattern.strip()
            for pattern in (allowed_tool_patterns or [])
            if isinstance(pattern, str) and pattern.strip()
        }
        self.denied_tool_patterns = {
            pattern.strip()
            for pattern in (denied_tool_patterns or [])
            if isinstance(pattern, str) and pattern.strip()
        }

    @classmethod
    def from_runtime_defaults(
        cls,
        enabled_servers: Iterable[str] | None = None,
        allowed_tool_patterns: Iterable[str] | None = None,
        denied_tool_patterns: Iterable[str] | None = None,
        *,
        enabled: bool = True,
    ) -> "ActionPolicy":
        env_allowed_tools = _parse_csv_env("OPEN_LLM_VTUBER_ALLOWED_TOOL_PATTERNS")
        env_denied_tools = _parse_csv_env("OPEN_LLM_VTUBER_DENIED_TOOL_PATTERNS")
        env_allowed_servers = _parse_csv_env("OPEN_LLM_VTUBER_ALLOWED_SERVERS")

        merged_allowed_servers = list(enabled_servers or []) + env_allowed_servers
        merged_allowed_tools = list(allowed_tool_patterns or []) + env_allowed_tools
        merged_denied_tools = list(denied_tool_patterns or []) + env_denied_tools

        return cls(
            allowed_servers=merged_allowed_servers,
            allowed_tool_patterns=merged_allowed_tools,
            denied_tool_patterns=merged_denied_tools,
            enabled=enabled,
        )

    def snapshot(self) -> dict[str, Any]:
        return {
            "enabled": self.enabled,
            "allowed_servers": sorted(self.allowed_servers),
            "allowed_tool_patterns": sorted(self.allowed_tool_patterns),
            "denied_tool_patterns": sorted(self.denied_tool_patterns),
        }

    def evaluate_structured_action(
        self, action_payload: dict[str, Any], metadata: dict[str, Any] | None = None
    ) -> ActionPolicyDecision:
        action_name = str(action_payload.get("action", "")).strip().lower()
        if not action_name:
            return ActionPolicyDecision(
                allowed=False,
                code="ACTION_POLICY_INVALID_PAYLOAD",
                reason="Structured action is missing the `action` field.",
            )

        if action_name == "respond":
            message = str(action_payload.get("message", "")).strip()
            if not message:
                return ActionPolicyDecision(
                    allowed=False,
                    code="ACTION_POLICY_EMPTY_RESPONSE",
                    reason="Respond action requires a non-empty `message`.",
                )
            return ActionPolicyDecision(
                allowed=True,
                code="ACTION_POLICY_RESPONSE_ALLOWED",
                reason="Response action is allowed.",
            )

        if action_name in {"search", "screen", "analyze_screen", "act", "tool"}:
            tool_name = (
                action_payload.get("tool_name")
                or action_payload.get("tool")
                or action_payload.get("name")
            )
            tool_args = action_payload.get("arguments", action_payload.get("args", {}))
            if not isinstance(tool_args, dict):
                tool_args = {"value": tool_args}
            return self.evaluate_tool_call(
                tool_name=str(tool_name) if tool_name else "",
                tool_args=tool_args,
                metadata=metadata,
            )

        return ActionPolicyDecision(
            allowed=False,
            code="ACTION_POLICY_UNKNOWN_ACTION",
            reason=f"Unsupported action type '{action_name}'.",
        )

    def evaluate_tool_call(
        self,
        tool_name: str,
        tool_args: dict[str, Any] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> ActionPolicyDecision:
        if not self.enabled:
            return ActionPolicyDecision(
                allowed=True,
                code="ACTION_POLICY_DISABLED",
                reason="Action policy is disabled.",
            )

        normalized_name = (tool_name or "").strip()
        args = tool_args or {}
        meta = metadata or {}
        related_server = str(meta.get("related_server", "")).strip()

        if not normalized_name:
            return ActionPolicyDecision(
                allowed=False,
                code="ACTION_POLICY_TOOL_NAME_MISSING",
                reason="Tool call rejected because tool name is missing.",
            )

        if self._matches_any(normalized_name, self.denied_tool_patterns):
            return ActionPolicyDecision(
                allowed=False,
                code="ACTION_POLICY_DENYLIST_MATCH",
                reason=f"Tool '{normalized_name}' is explicitly denylisted by policy.",
            )

        allowed_by_server = bool(
            related_server and related_server in self.allowed_servers
        )
        allowed_by_tool = self._matches_any(normalized_name, self.allowed_tool_patterns)

        if not (allowed_by_server or allowed_by_tool):
            if not self.allowed_servers and not self.allowed_tool_patterns:
                reason = (
                    "Tool call rejected: whitelist is empty (deny-by-default is active)."
                )
            else:
                reason = (
                    f"Tool '{normalized_name}' is not in allowed whitelist "
                    f"(server='{related_server or 'unknown'}')."
                )
            return ActionPolicyDecision(
                allowed=False,
                code="ACTION_POLICY_NOT_WHITELISTED",
                reason=reason,
            )

        if self._is_high_risk(normalized_name, args):
            if not self._is_confirmed(args, meta):
                return ActionPolicyDecision(
                    allowed=False,
                    code="ACTION_POLICY_CONFIRMATION_REQUIRED",
                    reason=(
                        f"Tool '{normalized_name}' is considered high-risk and requires explicit confirmation."
                    ),
                    requires_confirmation=True,
                    risk_level="high",
                )

        return ActionPolicyDecision(
            allowed=True,
            code="ACTION_POLICY_ALLOWED",
            reason=f"Tool '{normalized_name}' is allowed by action policy.",
            risk_level="high" if self._is_high_risk(normalized_name, args) else "low",
        )

    def _matches_any(self, value: str, patterns: set[str]) -> bool:
        if not patterns:
            return False
        return any(fnmatch(value, pattern) for pattern in patterns)

    def _is_high_risk(self, tool_name: str, tool_args: dict[str, Any]) -> bool:
        target = " ".join([tool_name.lower(), str(tool_args).lower()])
        return any(keyword in target for keyword in self.HIGH_RISK_KEYWORDS)

    def _is_confirmed(
        self, tool_args: dict[str, Any], metadata: dict[str, Any]
    ) -> bool:
        if bool(metadata.get("confirmed")):
            return True
        return bool(tool_args.get("confirmed") or tool_args.get("explicit_confirmation"))


def log_policy_decision(
    decision: ActionPolicyDecision, *, tool_name: str | None = None
) -> None:
    prefix = f"[{decision.code}]"
    suffix = f" tool={tool_name}" if tool_name else ""
    if decision.allowed:
        logger.info(f"{prefix}{suffix} {decision.reason}")
    elif decision.requires_confirmation:
        logger.warning(f"{prefix}{suffix} {decision.reason}")
    else:
        logger.warning(f"{prefix}{suffix} {decision.reason}")


def _parse_csv_env(key: str) -> list[str]:
    raw = os.getenv(key, "")
    if not raw:
        return []
    return [segment.strip() for segment in raw.split(",") if segment.strip()]
