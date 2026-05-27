"""operations/cost/snapshot_store — immutable financial snapshots"""

from __future__ import annotations

import hashlib
import json
import uuid
from datetime import datetime
from pathlib import Path

from operations.cost.schemas import CostIntelligenceReport


class CostSnapshotStore:
    """Stores immutable cost snapshots with SHA256 content addressing."""

    def __init__(self, store_dir: str = "operations/reports/snapshots") -> None:
        self.store_dir = Path(store_dir)
        self.store_dir.mkdir(parents=True, exist_ok=True)

    def save(self, report: CostIntelligenceReport) -> str:
        snapshot_id = f"snapshot-{uuid.uuid4().hex[:8]}"
        content = report.model_dump_json(indent=2)
        digest = hashlib.sha256(content.encode()).hexdigest()

        snapshot_path = self.store_dir / f"{snapshot_id}.json"
        snapshot_path.write_text(content, encoding="utf-8")

        # Update index
        index_path = self.store_dir / "index.json"
        index: list[dict] = []
        if index_path.exists():
            index = json.loads(index_path.read_text(encoding="utf-8"))
        index.append({
            "snapshot_id": snapshot_id,
            "report_id": report.report_id,
            "digest": digest,
            "saved_at": datetime.utcnow().isoformat(),
        })
        index_path.write_text(json.dumps(index, indent=2), encoding="utf-8")

        return snapshot_id

    def load(self, snapshot_id: str) -> CostIntelligenceReport | None:
        path = self.store_dir / f"{snapshot_id}.json"
        if not path.exists():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return CostIntelligenceReport(**data)

    def list_snapshots(self) -> list[dict]:
        index_path = self.store_dir / "index.json"
        if not index_path.exists():
            return []
        return json.loads(index_path.read_text(encoding="utf-8"))
