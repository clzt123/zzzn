"""risk/existential/drift_detector — irreversible governance drift detection"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from risk.existential.schemas import IrreversibleGovernanceDrift

PREFIX = "REX"


class IrreversibleGovernanceDriftDetector:
    """Detects governance drift vectors, computes magnitude, and assesses recovery feasibility."""

    def detect(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}

        vectors_input = data.get("vectors", [])
        baseline_magnitude = float(data.get("baseline_magnitude", 0.0))
        recovery_override = data.get("recovery_possible")

        # Process drift vectors
        drift_vector: list[str] = []
        if isinstance(vectors_input, list):
            drift_vector = [str(v) for v in vectors_input if v]

        # Compute drift magnitude: base + per-vector contribution
        per_vector_contribution = 8.0
        drift_magnitude = min(100.0, round(baseline_magnitude + len(drift_vector) * per_vector_contribution, 2))

        # Recovery assessment
        if recovery_override is not None:
            recovery_possible = bool(recovery_override)
        else:
            # Recovery possible if drift magnitude is below 70 and vectors are limited
            recovery_possible = drift_magnitude < 70.0 and len(drift_vector) <= 5

        # Hash drift vectors for tracking
        vector_hash_input = "|".join(sorted(drift_vector))
        _ = hashlib.sha256(vector_hash_input.encode()).hexdigest()

        return {
            "drift_vector": drift_vector,
            "drift_magnitude": drift_magnitude,
            "recovery_possible": recovery_possible,
        }

    def to_schema(self, result: dict[str, Any]) -> IrreversibleGovernanceDrift:
        return IrreversibleGovernanceDrift(
            drift_id=f"{PREFIX}-DRF-{uuid.uuid4().hex[:8]}",
            drift_vector=result["drift_vector"],
            drift_magnitude=result["drift_magnitude"],
            recovery_possible=result["recovery_possible"],
        )
