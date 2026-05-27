from __future__ import annotations

import hashlib
import uuid

from governance.operations_council.schemas import ExecutiveReviewSchedule, PREFIX


class ExecutiveReviewScheduler:
    """Schedules executive reviews and monitors compliance."""

    def __init__(self) -> None:
        self._data: dict = {}

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        schedule_id = data.get("schedule_id", f"{PREFIX}-ER-{uuid.uuid4().hex[:8]}")
        scheduled_reviews = data.get("scheduled_reviews", 0)
        reviews_completed = data.get("reviews_completed", 0)
        upcoming_deadlines = data.get("upcoming_deadlines", [])
        compliance_score = data.get("compliance_score", 0.0)
        if scheduled_reviews > 0 and compliance_score == 0.0:
            compliance_score = round(reviews_completed / scheduled_reviews, 4)

        raw = f"{schedule_id}:{scheduled_reviews}:{reviews_completed}:{(compliance_score if scheduled_reviews else 0.0):.4f}"
        schedule_hash = hashlib.sha256(raw.encode()).hexdigest()

        self._data = {
            "schedule_id": schedule_id,
            "scheduled_reviews": scheduled_reviews,
            "reviews_completed": reviews_completed,
            "upcoming_deadlines": list(upcoming_deadlines),
            "schedule_hash": schedule_hash,
            "compliance_score": compliance_score,
        }
        return self._data

    def to_schema(self, result: dict) -> ExecutiveReviewSchedule:
        return ExecutiveReviewSchedule(**result)
