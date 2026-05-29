"""executive/operational_command/intervention_matrix â?operator intervention matrix component"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any, Dict

from operations.executive.operational_command.schemas import OperatorInterventionMatrix


class OperatorInterventionMatrixBuilder:
    """Builds the operator intervention matrix."""

    def run(self, data: Any | None = None) -> dict:
        payload = data if isinstance(data, dict) else {}
        intervention_hotspots = max(0, int(payload.get("intervention_hotspots", 0)))
        matrix_coverage = max(0.0, min(1.0, float(payload.get("matrix_coverage", 1.0))))
        intervention_severity_levels = payload.get("intervention_severity_levels", [])

        raw = f"{intervention_hotspots}:{matrix_coverage}:{','.join(intervention_severity_levels)}"
        matrix_hash = hashlib.sha256(raw.encode()).hexdigest()

        matrix_id = f"EOC-OI-{uuid.uuid4().hex[:8]}"

        return {
            "matrix_id": matrix_id,
            "intervention_hotspots": intervention_hotspots,
            "matrix_coverage": matrix_coverage,
            "intervention_severity_levels": list(intervention_severity_levels),
            "matrix_hash": matrix_hash,
        }

    def to_schema(self, result: dict) -> OperatorInterventionMatrix:
        return OperatorInterventionMatrix(**result)
