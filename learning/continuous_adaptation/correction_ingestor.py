from __future__ import annotations

import hashlib
import uuid

from .schemas import OperatorCorrectionIngestion


class OperatorCorrectionIngestor:
    """Ingests operator corrections and tracks lineage."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        correction_id = data.get("correction_id", str(uuid.uuid4()))
        corrections_ingested = data.get("corrections_ingested", 5)
        correction_acceptance_rate = data.get("correction_acceptance_rate", 0.8)
        labeled_corrections = data.get("labeled_corrections", ["fix-001", "fix-002", "fix-003"])

        # Compute lineage hash from all corrections
        lineage_hasher = hashlib.sha256()
        for correction in labeled_corrections:
            lineage_hasher.update(correction.encode())
        correction_lineage_hash = data.get("correction_lineage_hash", lineage_hasher.hexdigest())

        return {
            "correction_id": correction_id,
            "corrections_ingested": corrections_ingested,
            "correction_acceptance_rate": correction_acceptance_rate,
            "labeled_corrections": labeled_corrections,
            "correction_lineage_hash": correction_lineage_hash,
        }

    def to_schema(self, result: dict) -> OperatorCorrectionIngestion:
        return OperatorCorrectionIngestion(
            correction_id=result["correction_id"],
            corrections_ingested=result["corrections_ingested"],
            correction_acceptance_rate=result["correction_acceptance_rate"],
            labeled_corrections=result["labeled_corrections"],
            correction_lineage_hash=result["correction_lineage_hash"],
        )
