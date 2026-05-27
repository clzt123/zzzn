from __future__ import annotations

import hashlib
from typing import Optional

from symbiotic.human_ai_ops.schemas import OperatorCoLearningSession


__version__: str = "1.0.0"


class OperatorCoLearningEngine:
    """Engine that models operator skill acquisition through AI co-learning."""

    def run(self, data: Optional[dict] = None) -> dict:
        if data is None:
            data = {}

        operator_id = str(data.get("operator_id", "anon"))
        skill_focus = str(data.get("skill_focus", ""))
        learning_gain = round(float(data.get("learning_gain", 0.0)), 4)
        interaction_count = int(data.get("interaction_count", 0))

        # Clamp
        learning_gain = max(0.0, min(1.0, learning_gain))
        interaction_count = max(0, interaction_count)

        content_str = f"{operator_id}|{skill_focus}|{learning_gain:.4f}|{interaction_count}"
        session_hash = hashlib.sha256(content_str.encode("utf-8")).hexdigest()

        return {
            "operator_id": operator_id,
            "skill_focus": skill_focus,
            "learning_gain": learning_gain,
            "interaction_count": interaction_count,
            "session_hash": session_hash,
        }

    def to_schema(self, result: dict) -> OperatorCoLearningSession:
        return OperatorCoLearningSession(
            operator_id=result["operator_id"],
            skill_focus=result["skill_focus"],
            learning_gain=result["learning_gain"],
            interaction_count=result["interaction_count"],
            session_hash=result["session_hash"],
        )
