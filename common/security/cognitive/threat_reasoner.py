"""security/cognitive/threat_reasoner — autonomous threat reasoning engine"""

from __future__ import annotations

import hashlib
import uuid

from common.security.cognitive.schemas import ThreatReasoning


class AutonomousThreatReasoner:
    """Autonomously reasons about security threats with explainable reasoning chains."""

    def reason(self, data: dict | None = None) -> dict:
        data = data or {}
        indicators = data.get("indicators", [])
        context = data.get("context", {})

        severity = 0.0
        reasoning_chain: list[str] = []
        category = "benign"

        category_priority = {"benign": 0, "suspicious": 1, "malicious": 2, "critical": 3}
        for ind in indicators:
            chain_step = f"Analyzed indicator: {ind}"
            reasoning_chain.append(chain_step)
            new_category = category
            if "anomaly" in str(ind).lower():
                severity += 25.0
                new_category = "suspicious"
            if "injection" in str(ind).lower():
                severity += 40.0
                new_category = "malicious"
            if "breach" in str(ind).lower():
                severity += 50.0
                new_category = "critical"
            if category_priority[new_category] > category_priority[category]:
                category = new_category

        confidence = min(100.0, len(reasoning_chain) * 30.0)
        response = "escalate" if severity >= 80 else "investigate" if severity >= 40 else "monitor"

        return {
            "threat_category": category,
            "severity_score": min(100.0, severity),
            "reasoning_chain": reasoning_chain,
            "detected_indicators": indicators,
            "recommended_response": response,
            "confidence_pct": round(confidence, 2),
        }

    def to_schema(self, result: dict) -> ThreatReasoning:
        return ThreatReasoning(
            threat_id=f"CS-TR-{uuid.uuid4().hex[:8]}",
            threat_category=result.get("threat_category", "unknown"),
            severity_score=result.get("severity_score", 0.0),
            reasoning_chain=result.get("reasoning_chain", []),
            detected_indicators=result.get("detected_indicators", []),
            recommended_response=result.get("recommended_response", "monitor"),
            confidence_pct=result.get("confidence_pct", 0.0),
        )
