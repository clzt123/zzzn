from __future__ import annotations

import hashlib
import uuid

from governance.operations_council.schemas import IncidentAdjudication, PREFIX


class IncidentAdjudicationEngine:
    """Adjudicates governance incidents and tracks ruling accuracy."""

    def __init__(self) -> None:
        self._data: dict = {}

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        adjudication_id = data.get("adjudication_id", f"{PREFIX}-IA-{uuid.uuid4().hex[:8]}")
        incidents_adjudicated = data.get("incidents_adjudicated", 0)
        adjudication_accuracy = data.get("adjudication_accuracy", 0.0)
        adjudication_rulings = data.get("adjudication_rulings", [])
        appeals_filed = data.get("appeals_filed", 0)

        raw = f"{adjudication_id}:{incidents_adjudicated}:{(adjudication_accuracy if incidents_adjudicated else 0.0):.4f}:{appeals_filed}"
        ruling_hash = hashlib.sha256(raw.encode()).hexdigest()

        self._data = {
            "adjudication_id": adjudication_id,
            "incidents_adjudicated": incidents_adjudicated,
            "adjudication_accuracy": adjudication_accuracy,
            "adjudication_rulings": list(adjudication_rulings),
            "ruling_hash": ruling_hash,
            "appeals_filed": appeals_filed,
        }
        return self._data

    def to_schema(self, result: dict) -> IncidentAdjudication:
        return IncidentAdjudication(**result)
