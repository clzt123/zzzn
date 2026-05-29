"""security/cognitive/abuse_detector — AI abuse pattern detection engine"""

from __future__ import annotations

import uuid

from common.security.cognitive.schemas import AIAbusePattern


class AIAbusePatternDetector:
    """Detects patterns of AI abuse including unauthorized access and misuse."""

    def detect(self, data: dict | None = None) -> dict:
        data = data or {}
        usage_records = data.get("usage_records", [])
        patterns: list[dict] = []

        abuse_indicators = {
            "excessive_rate": "rate_limiting",
            "unauthorized_model": "unauthorized_access",
            "data_extraction": "data_exfiltration",
            "prompt_bombing": "denial_of_service",
        }

        for record in usage_records:
            indicator = record.get("indicator", "")
            category = abuse_indicators.get(indicator, "unknown")
            auto_blocked = category in ("unauthorized_access", "denial_of_service")

            patterns.append({
                "abuse_category": category,
                "pattern_signature": f"ABUSE-{category}-{uuid.uuid4().hex[:6]}",
                "occurrence_count": record.get("count", 1),
                "affected_tenants": record.get("tenants", []),
                "auto_blocked": auto_blocked,
            })

        return {
            "total_patterns": len(patterns),
            "patterns": patterns,
            "any_blocked": any(p["auto_blocked"] for p in patterns),
        }

    def to_schema(self, result: dict) -> AIAbusePattern:
        patterns = result.get("patterns", [{}])
        p = patterns[0] if patterns else {}
        return AIAbusePattern(
            pattern_id=f"CS-AAP-{uuid.uuid4().hex[:8]}",
            abuse_category=p.get("abuse_category", "unauthorized_access"),
            pattern_signature=p.get("pattern_signature", ""),
            occurrence_count=p.get("occurrence_count", 0),
            affected_tenants=p.get("affected_tenants", []),
            auto_blocked=p.get("auto_blocked", False),
        )
