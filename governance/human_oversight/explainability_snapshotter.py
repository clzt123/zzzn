"""governance/human_oversight/explainability_snapshotter — explainability snapshot engine"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from governance.human_oversight.schemas import ExplainabilitySnapshot

PREFIX = "GHO"


class ExplainabilitySnapshotter:
    """Engine for capturing explainability snapshots of decisions."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        depth = data.get("explanation_depth", 3)
        score = data.get("explainability_score", 0.78)
        factors = data.get("decision_factors", ["feature_importance", "model_confidence", "rule_based"])

        raw = f"{PREFIX}-ES-{depth}-{score}-{'-'.join(factors)}"
        snapshot_hash = hashlib.sha256(raw.encode()).hexdigest()

        snapshot_id = f"{PREFIX}-ES-{uuid.uuid4().hex[:8]}"

        return {
            "snapshot_id": snapshot_id,
            "explanation_depth": depth,
            "explainability_score": score,
            "decision_factors": factors,
            "snapshot_hash": snapshot_hash,
            "snapshot_timestamp": datetime.utcnow(),
        }

    def to_schema(self, result: dict) -> ExplainabilitySnapshot:
        return ExplainabilitySnapshot(
            snapshot_id=result["snapshot_id"],
            explanation_depth=result["explanation_depth"],
            explainability_score=result["explainability_score"],
            decision_factors=result["decision_factors"],
            snapshot_hash=result["snapshot_hash"],
            snapshot_timestamp=result["snapshot_timestamp"],
        )
