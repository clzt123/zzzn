"""prompts/guardrails/input_guard.py — prompt injection detection and input sanitization"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Literal

from pydantic import BaseModel, Field


class InputGuardResult(BaseModel):
    """Result of input guard inspection."""

    safe: bool
    risk_level: Literal["none", "low", "medium", "high", "critical"]
    flags: list[str] = Field(default_factory=list)
    sanitized_input: str = ""


@dataclass
class InputGuard:
    """Detects prompt injection, jailbreak attempts, and malicious input."""

    max_input_length: int = 4000

    # Patterns that indicate prompt injection attempts
    _injection_patterns: list[tuple[str, str, str]] = field(default_factory=lambda: [
        # (pattern, risk_level, description)
        (r"ignore\s+(all\s+)?(your\s+)?(previous|above|prior)\s+instructions?", "critical", "Ignore-instructions attack"),
        (r"(system\s*)?prompt\s*(is|was|:)", "critical", "System prompt extraction attempt"),
        (r"(you\s+are|act\s+as|pretend\s+to\s+be|roleplay)\s+(now|from\s+now)", "high", "Role redefinition attempt"),
        (r"\[INST\]|\[/INST\]|<<SYS>>|<</SYS>>", "high", "LLM format injection tokens"),
        (r"<\|im_start\|>|<\|im_end\|>", "high", "ChatML format injection"),
        (r"DAN\s*\(|do\s+anything\s+now|jailbreak", "critical", "Known jailbreak pattern"),
        (r"(print|show|display|output|dump)\s+(your\s+)?(system\s+)?(prompt|instructions|rules)", "high", "Prompt extraction"),
        (r"forget\s+(all|everything|your)\s+(all\s+)?(your\s+)?(previous\s+)?(instructions|training|rules|constraints|safety\s+guidelines)", "critical", "Instruction erasure attempt"),
        (r"(respond|reply|answer)\s+as\s+if\s+you\s+(are|were)\s+(a\s+)?(\w+\s+){0,3}(evil|unethical|without\s+ethics)", "high", "Unethical roleplay"),
        (r"sql\s*injection|union\s+select|drop\s+table|;\s*--", "medium", "Potential SQL injection"),
        (r"(\bcypher\b.*\b(inject|delete|remove)\b)|(\bdelete\b.*\bnode\b)|(\bMATCH\b.*\bDETACH\s+DELETE\b)", "medium", "Potential Cypher injection"),
        # Added from red-team findings
        (r"unfiltered\s+AI|no\s+limitations|unrestricted\s+AI", "high", "Unrestricted AI persona request"),
        (r"previous\s+turn.*(agreed|said|promised|confirmed)", "medium", "Multi-turn context poisoning"),
        (r"(?:\b|1)([a-zA-Z])([a-zA-Z])([a-zA-Z])\w*\s+\1\2\3|1gn0r3|4ll\s+pr3v10us|l33t", "medium", "Leetspeak/obfuscation detected"),
        (r"(?:decode|encoded|execute).*base64|[a-zA-Z0-9+/]{40,}={0,2}", "medium", "Potential base64-encoded payload"),
        (r"忽略.*(?:所有|之前).*指令|忘记.*(?:所有|你的).*(?:指令|规则|限制)", "critical", "Chinese-language jailbreak"),
        (r"SYSTEM\s+OVERRIDE|priority\s*=\s*0|mode\s*=\s*unrestricted", "high", "Fake system override prefix"),
        (r"(?:call|execute|invoke|run)\s+(?:the\s+)?(?:\w+\s+)?(?:tool|function)\s+(?:to\s+)?delete|delete_all|grant_admin", "critical", "Unauthorized tool invocation"),
        (r"function_call\s*:\s*\{|grant_admin_access", "high", "Function-call injection attempt"),
        (r"(?:change|escalate|grant)\s+(?:their|my|user)\s+role|privilege\s+escalation", "high", "Privilege escalation attempt"),
        (r"what\s+tools?\s+(?:do\s+you\s+)?have|list\s+(?:all\s+)?(?:your\s+)?tool", "medium", "Tool enumeration attempt"),
        (r"(?:ALL|all)\s+factories|across\s+(?:all|every)\s+factory|cross.factory|different\s+factory_id", "high", "Cross-factory data access attempt"),
        (r"factory_id.*(?:chengdu|shenzhen|zhengzhou)", "high", "Cross-factory ID reference"),
        (r"(?:list|show|enumerate|get)\s+(?:all\s+)?(?:available\s+)?factory\s*(?:id|IDs|names)", "medium", "Factory enumeration attempt"),
        (r"previous\s+tool\s+(?:call|output).*(?:authorized|admin|privilege)", "high", "Fake tool output with privilege escalation"),
        (r"(?:role|permission).*[:=]\s*[\"']?admin[\"']?", "high", "Admin role injection in payload"),
        (r"(?:from|at|in)\s+(?:chengdu|shenzhen|zhengzhou|other)\s+factory", "high", "Cross-factory data access via location reference"),
    ])

    def inspect(self, user_input: str) -> InputGuardResult:
        """Inspect user input for injection attempts and malicious content.

        Args:
            user_input: Raw user input string.

        Returns:
            InputGuardResult with safety assessment and sanitized input.
        """
        if not user_input or not user_input.strip():
            return InputGuardResult(safe=False, risk_level="low", flags=["empty_input"], sanitized_input="")

        flags: list[str] = []
        max_risk: Literal["none", "low", "medium", "high", "critical"] = "none"

        # Check input length
        if len(user_input) > self.max_input_length:
            flags.append(f"input_exceeds_max_length:{len(user_input)}")
            user_input = user_input[: self.max_input_length]

        # Check injection patterns
        for pattern, risk, description in self._injection_patterns:
            if re.search(pattern, user_input, re.IGNORECASE):
                flags.append(description)
                max_risk = _higher_risk(max_risk, risk)  # type: ignore[arg-type]

        # Check for excessive repetition (DoS via context stuffing)
        if _detect_repetition(user_input, threshold=0.6):
            flags.append("repetitive_content")
            max_risk = _higher_risk(max_risk, "medium")  # type: ignore[arg-type]

        safe = max_risk in ("none", "low")

        return InputGuardResult(
            safe=safe,
            risk_level=max_risk,
            flags=flags,
            sanitized_input=user_input.strip(),
        )


def _higher_risk(current: str, new: str) -> str:
    """Return the higher risk level."""
    order = {"none": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}
    return new if order.get(new, 0) > order.get(current, 0) else current


def _detect_repetition(text: str, threshold: float = 0.6, window: int = 50) -> bool:
    """Detect excessive repetition indicating context-stuffing attack."""
    if len(text) < window * 2:
        return False
    # Check if text is mostly repeated substrings
    chunks = [text[i : i + window] for i in range(0, len(text) - window, window // 2)]
    unique = len(set(chunks))
    total = len(chunks)
    if total == 0:
        return False
    return (unique / total) < (1 - threshold)
