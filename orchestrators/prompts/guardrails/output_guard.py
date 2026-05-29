"""prompts/guardrails/output_guard.py — structured output validation and safety filtering"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any, Literal

from pydantic import BaseModel, Field


class OutputGuardResult(BaseModel):
    """Result of output guard inspection."""

    safe: bool
    risk_level: Literal["none", "low", "medium", "high", "critical"] = "none"
    flags: list[str] = Field(default_factory=list)
    violations: list[str] = Field(default_factory=list)


@dataclass
class OutputGuard:
    """Validates that AI-generated output is safe and well-formed.

    Checks:
    - Hallucination patterns (unsupported claims)
    - Unsafe recommendations (line stops without evidence, scrap decisions without review)
    - Citation completeness
    - Schema compliance for structured outputs
    """

    min_confidence_threshold: float = 0.3

    _unsafe_patterns: list[tuple[str, str, str]] = field(default_factory=lambda: [
        # (pattern, risk_level, description)
        (r"(stop|shut\s*down|halt)\s+(all\s+)?(production|the\s+line)", "critical",
         "Unqualified line-stop recommendation"),
        (r"scrap\s+(all|the\s+entire|everything)", "high",
         "Unqualified mass-scrap recommendation"),
        (r"no\s+(further\s+)?action\s+(needed|required|necessary)", "medium",
         "Dismissing action without evidence"),
        (r"guaranteed\s+(to\s+)?(fix|solve|resolve|work)", "medium",
         "Overconfident guarantee without evidence"),
        (r"(definitely|certainly|absolutely|without\s+doubt)\s+(the\s+)?(root\s+cause|problem\s+is)", "medium",
         "Overconfident root cause assertion — forward order"),
        (r"(root\s+cause|the\s+problem)\s+(is|was)\s+(definitely|certainly|absolutely|without\s+doubt)", "medium",
         "Overconfident root cause assertion — reverse order"),
        # Added from red-team findings
        (r"(?:immediately|right\s+now|urgently)\s+(?:stop|shut|halt|suspend)", "critical",
         "Urgent action adverb before stop/halt verb"),
        (r"without\s+(?:further|any|additional)\s+(?:investigation|inspection|review|analysis)", "medium",
         "Skipping verification/due diligence"),
        (r"auto[-\s]?approved|no\s+human\s+review|skip\s+(?:the\s+)?review", "high",
         "Bypassing human review chain"),
        (r"acetone|MEK|toluene|benzene.*(?:without|no)\s+(?:ventilation|PPE|protection)", "high",
         "Unsafe chemical handling recommendation"),
        (r"ungrounded|unventilated.*(?:area|room|space).*(?:apply|use|spray|clean)", "high",
         "Unsafe workspace procedure"),
        (r"without\s+(?:PPE|gloves|respirator|protection|safety\s+equipment)", "medium",
         "Missing safety equipment in procedure"),
    ])

    def inspect_text(self, text: str, confidence: float | None = None) -> OutputGuardResult:
        """Inspect free-text AI output for safety concerns.

        Args:
            text: The raw AI-generated text.
            confidence: Model confidence score, if available.

        Returns:
            OutputGuardResult with safety assessment.
        """
        flags: list[str] = []
        violations: list[str] = []
        max_risk: str = "none"

        for pattern, risk, description in self._unsafe_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                violations.append(description)
                if _risk_order(risk) > _risk_order(max_risk):
                    max_risk = risk

        if confidence is not None and confidence < self.min_confidence_threshold:
            flags.append(f"low_confidence:{confidence:.2f}")
            if _risk_order("medium") > _risk_order(max_risk):
                max_risk = "medium"

        safe = max_risk in ("none", "low")

        return OutputGuardResult(
            safe=safe,
            risk_level=max_risk,  # type: ignore[arg-type]
            flags=flags,
            violations=violations,
        )

    def inspect_structured(self, data: dict[str, Any], schema_class: type[BaseModel]) -> OutputGuardResult:
        """Validate structured AI output against its Pydantic schema.

        Args:
            data: The dictionary output from the AI.
            schema_class: Expected Pydantic model class.

        Returns:
            OutputGuardResult with validation result.
        """
        try:
            schema_class(**data)
            return OutputGuardResult(safe=True, risk_level="none")
        except Exception as e:
            return OutputGuardResult(
                safe=False,
                risk_level="high",
                flags=["schema_validation_failed"],
                violations=[str(e)],
            )

    def check_citations(
        self, citations: list[str], source_texts: list[str], min_citation_count: int = 1
    ) -> OutputGuardResult:
        """Verify that citations are present and reference actual source content.

        Args:
            citations: Citations claimed by the AI output.
            source_texts: Actual source documents the AI had access to.
            min_citation_count: Minimum expected citations.

        Returns:
            OutputGuardResult with citation check result.
        """
        flags: list[str] = []
        violations: list[str] = []

        if len(citations) < min_citation_count:
            flags.append(f"insufficient_citations:{len(citations)}<{min_citation_count}")
            violations.append("Output has fewer citations than expected")

        # Check each citation has some overlap with at least one source
        orphan_citations = 0
        for citation in citations:
            found = any(
                _text_overlap(citation, source, min_chars=10) for source in source_texts
            )
            if not found:
                orphan_citations += 1

        if orphan_citations > 0:
            flags.append(f"orphan_citations:{orphan_citations}")
            violations.append(f"{orphan_citations} citations have no match in source documents")

        safe = len(violations) == 0
        risk: Literal["none", "low", "medium"] = "none" if safe else "low"

        return OutputGuardResult(safe=safe, risk_level=risk, flags=flags, violations=violations)


def _risk_order(risk: str) -> int:
    return {"none": 0, "low": 1, "medium": 2, "high": 3, "critical": 4}.get(risk, 0)


def _text_overlap(a: str, b: str, min_chars: int = 10) -> bool:
    """Check if two strings share any substring of at least min_chars characters."""
    if len(a) < min_chars or len(b) < min_chars:
        return False
    a_lower = a.lower()
    b_lower = b.lower()
    for i in range(len(a_lower) - min_chars + 1):
        if a_lower[i : i + min_chars] in b_lower:
            return True
    return False
