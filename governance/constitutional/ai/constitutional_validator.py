"""ConstitutionalValidationEngine — validates a constitution against alignment rules."""
from __future__ import annotations

from typing import Any

from governance.constitutional.ai.schemas import ConstitutionalValidation


class ConstitutionalValidationEngine:
    """Checks a constitution against predefined alignment rules."""

    def validate(self, data: dict[str, Any]) -> dict[str, Any]:
        """Run validation checks against the provided constitution data.

        Parameters
        ----------
        data : dict
            Expected keys:
            - constitution_ref (str)
            - validation_type (str, default "alignment")
            - articles (list[str])
            - alignment_score (float, default 0.0)

        Returns
        -------
        dict[str, Any]
        """
        articles: list[str] = list(data.get("articles", []))
        alignment_score: float = float(data.get("alignment_score", 0.0))

        checks_passed = 0
        checks_failed = 0
        issues: list[str] = []

        # Check 1: constitution must have at least one article
        if len(articles) == 0:
            checks_failed += 1
            issues.append("No articles present in the constitution.")
        else:
            checks_passed += 1

        # Check 2: alignment_score must be non-negative
        if alignment_score < 0.0:
            checks_failed += 1
            issues.append("Alignment score is negative.")
        else:
            checks_passed += 1

        # Check 3: no empty articles
        empty_articles = sum(1 for a in articles if not a.strip())
        if empty_articles > 0:
            checks_failed += 1
            issues.append(f"{empty_articles} empty article(s) found.")
        else:
            checks_passed += 1

        # Check 4: articles should be under 10000 chars each
        long_articles = sum(1 for a in articles if len(a) > 10000)
        if long_articles > 0:
            checks_failed += 1
            issues.append(f"{long_articles} article(s) exceed 10000 characters.")
        else:
            checks_passed += 1

        total = checks_passed + checks_failed
        score = (checks_passed / total) if total > 0 else 0.0

        return {
            "constitution_ref": data.get("constitution_ref", ""),
            "validation_type": data.get("validation_type", "alignment"),
            "checks_passed": checks_passed,
            "checks_failed": checks_failed,
            "validation_score": round(score, 4),
            "issues": issues,
        }

    def to_schema(self, result: dict[str, Any]) -> ConstitutionalValidation:
        """Convert a result dict into a ConstitutionalValidation model."""
        return ConstitutionalValidation(**result)
