from __future__ import annotations

import hashlib
import uuid

from governance.operations_council.schemas import AIChangeReview, PREFIX


class AIChangeReviewBoard:
    """Reviews AI-generated changes for governance approval."""

    def __init__(self) -> None:
        self._data: dict = {}

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        review_id = data.get("review_id", f"{PREFIX}-CR-{uuid.uuid4().hex[:8]}")
        changes_reviewed = data.get("changes_reviewed", 0)
        changes_approved = data.get("changes_approved", 0)
        changes_rejected = data.get("changes_rejected", 0)
        review_decisions = data.get("review_decisions", [])
        total = changes_reviewed or 1
        review_completeness = (changes_approved + changes_rejected) / total

        raw = f"{changes_reviewed}:{changes_approved}:{changes_rejected}"
        review_hash = hashlib.sha256(raw.encode()).hexdigest()

        self._data = {
            "review_id": review_id,
            "changes_reviewed": changes_reviewed,
            "changes_approved": changes_approved,
            "changes_rejected": changes_rejected,
            "review_decisions": list(review_decisions),
            "review_hash": review_hash,
            "review_completeness": round(review_completeness, 4),
        }
        return self._data

    def to_schema(self, result: dict) -> AIChangeReview:
        return AIChangeReview(**result)
