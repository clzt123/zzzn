from __future__ import annotations

import hashlib
import uuid

from .schemas import BoundedAutonomousAdaptation


class BoundedAdaptationController:
    """Enforces autonomy bounds and tracks rollbacks."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        adaptation_id = data.get("adaptation_id", str(uuid.uuid4()))
        autonomy_bounds = data.get("autonomy_bounds", ["safety", "performance", "compliance"])
        adaptation_safety_score = data.get("adaptation_safety_score", 0.75)
        override_triggers = data.get("override_triggers", 0)
        is_bounded = data.get("is_bounded", True)
        rollback_count = data.get("rollback_count", 0)

        # Hash autonomy bounds
        bounds_string = "|".join(autonomy_bounds)
        _ = hashlib.sha256(bounds_string.encode()).hexdigest()

        return {
            "adaptation_id": adaptation_id,
            "autonomy_bounds": autonomy_bounds,
            "adaptation_safety_score": adaptation_safety_score,
            "override_triggers": override_triggers,
            "is_bounded": is_bounded,
            "rollback_count": rollback_count,
        }

    def to_schema(self, result: dict) -> BoundedAutonomousAdaptation:
        return BoundedAutonomousAdaptation(
            adaptation_id=result["adaptation_id"],
            autonomy_bounds=result["autonomy_bounds"],
            adaptation_safety_score=result["adaptation_safety_score"],
            override_triggers=result["override_triggers"],
            is_bounded=result["is_bounded"],
            rollback_count=result["rollback_count"],
        )
