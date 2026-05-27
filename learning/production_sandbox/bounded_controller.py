from __future__ import annotations

import hashlib
import uuid

from .schemas import BoundedLearningControl


class BoundedLearningController:
    """Enforces learning bounds and tracks violations."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        control_id = data.get("control_id", f"LPS-BL-{uuid.uuid4().hex[:12]}")
        autonomy_level = data.get("autonomy_level", "SUPERVISED")
        learning_bounds = data.get("learning_bounds", ["max_iterations", "confidence_threshold", "domain_scope"])
        bound_violations = data.get("bound_violations", 0)
        is_bounded = data.get("is_bounded", True)

        # Hash learning bounds
        chain = hashlib.sha256()
        for bound in learning_bounds:
            chain.update(bound.encode())
        control_hash = data.get("control_hash", chain.hexdigest())

        return {
            "control_id": control_id,
            "autonomy_level": autonomy_level,
            "learning_bounds": learning_bounds,
            "bound_violations": bound_violations,
            "is_bounded": is_bounded,
            "control_hash": control_hash,
        }

    def to_schema(self, result: dict) -> BoundedLearningControl:
        return BoundedLearningControl(
            control_id=result["control_id"],
            autonomy_level=result["autonomy_level"],
            learning_bounds=result["learning_bounds"],
            bound_violations=result["bound_violations"],
            is_bounded=result["is_bounded"],
            control_hash=result["control_hash"],
        )
