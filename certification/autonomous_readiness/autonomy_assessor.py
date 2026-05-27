from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any, Dict, Optional

from .schemas import AutonomyLevelAssessment, PREFIX


def _determine_level(score: float) -> str:
    if score < 0.2:
        return "LEVEL_0"
    elif score < 0.4:
        return "LEVEL_1"
    elif score < 0.6:
        return "LEVEL_2"
    elif score < 0.8:
        return "LEVEL_3"
    else:
        return "LEVEL_4"


class AutonomyLevelAssessor:
    def run(self, data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        score: float = 0.0
        criteria: list[str] = []
        leveled_up: bool = False

        if data is not None:
            score = float(data.get("score", 0.0))
            score = max(0.0, min(1.0, score))
            prev_level = data.get("previous_level", "LEVEL_0")
            criteria = list(data.get("criteria", []))

        current_level = _determine_level(score)

        if data is not None:
            prev_level_num = int(prev_level.split("_")[1])
            current_level_num = int(current_level.split("_")[1])
            leveled_up = current_level_num > prev_level_num

        payload = {
            "score": score,
            "current_level": current_level,
            "criteria": sorted(criteria),
        }
        assessment_hash = hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()
        ).hexdigest()

        return {
            "level_score": score,
            "current_level": current_level,
            "assessment_criteria": criteria,
            "leveled_up": leveled_up,
            "assessment_hash": assessment_hash,
        }

    def to_schema(self, result: Dict[str, Any]) -> AutonomyLevelAssessment:
        return AutonomyLevelAssessment(
            assessment_id=f"{PREFIX}-AL-{uuid.uuid4().hex[:12]}",
            current_level=result.get("current_level", "LEVEL_0"),
            level_score=result.get("level_score", 0.0),
            assessment_criteria=result.get("assessment_criteria", []),
            leveled_up=result.get("leveled_up", False),
            assessment_hash=result.get("assessment_hash", ""),
        )
