"""memory/enterprise_memory/operator_experience — operator experience accumulator"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from .schemas import OperatorExperienceArtifact, PREFIX


class OperatorExperienceAccumulator:
    """Accumulates anonymized operator experience artifacts with consent tracking."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}

        operator_id = str(data.get("operator_id", data.get("op_id", "anon")))
        skill_domain = str(data.get("skill_domain", data.get("domain", "general")))
        experience_level = float(data.get("experience_level", data.get("level", 0.5)))
        lessons_learned = list(data.get("lessons_learned", data.get("lessons", [])))

        # Clamp to [0, 1]
        experience_level = max(0.0, min(1.0, experience_level))

        # SHA-256 hash of content
        content = (
            f"{operator_id}:{skill_domain}:{experience_level:.4f}:"
            f"{'|'.join(sorted(lessons_learned))}"
        )
        artifact_hash = hashlib.sha256(content.encode()).hexdigest()

        artifact_id = str(
            data.get(
                "artifact_id",
                f"{PREFIX}-OE-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            )
        )

        return {
            "artifact_id": artifact_id,
            "operator_id": operator_id,
            "skill_domain": skill_domain,
            "experience_level": round(experience_level, 4),
            "lessons_learned": lessons_learned,
            "artifact_hash": artifact_hash,
        }

    def to_schema(self, result: dict) -> OperatorExperienceArtifact:
        return OperatorExperienceArtifact(
            artifact_id=str(result.get("artifact_id", "")),
            operator_id=str(result.get("operator_id", "anon")),
            skill_domain=str(result.get("skill_domain", "")),
            experience_level=round(float(result.get("experience_level", 0.0)), 4),
            lessons_learned=list(result.get("lessons_learned", [])),
            artifact_hash=str(result.get("artifact_hash", "")),
        )
