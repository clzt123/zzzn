"""memory/enterprise_memory/strategic_trace — strategic decision tracer"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from .schemas import StrategicDecisionTrace, PREFIX


class StrategicDecisionTracer:
    """Traces strategic decisions with outcome observation and quality scoring."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}

        decision_description = str(data.get("decision_description", data.get("description", "")))
        decision_context = str(data.get("decision_context", data.get("context", "")))
        outcome_observed = str(data.get("outcome_observed", data.get("outcome", "")))
        decision_quality = float(data.get("decision_quality", data.get("quality", 0.5)))

        # Clamp to [0, 1]
        decision_quality = max(0.0, min(1.0, decision_quality))

        # SHA-256 hash of content
        content = (
            f"{decision_description}:{decision_context}:{outcome_observed}:"
            f"{decision_quality:.4f}"
        )
        trace_hash = hashlib.sha256(content.encode()).hexdigest()

        trace_id = str(
            data.get(
                "trace_id",
                f"{PREFIX}-SD-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            )
        )

        return {
            "trace_id": trace_id,
            "decision_description": decision_description,
            "decision_context": decision_context,
            "outcome_observed": outcome_observed,
            "decision_quality": round(decision_quality, 4),
            "trace_hash": trace_hash,
        }

    def to_schema(self, result: dict) -> StrategicDecisionTrace:
        return StrategicDecisionTrace(
            trace_id=str(result.get("trace_id", "")),
            decision_description=str(result.get("decision_description", "")),
            decision_context=str(result.get("decision_context", "")),
            outcome_observed=str(result.get("outcome_observed", "")),
            decision_quality=round(float(result.get("decision_quality", 0.0)), 4),
            trace_hash=str(result.get("trace_hash", "")),
        )
