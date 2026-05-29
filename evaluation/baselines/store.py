"""evaluation/baselines/store.py — filesystem-based immutable snapshot storage"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone
from pathlib import Path

from evaluation.baselines.schemas import (
    BaselineIndex,
    BaselineMetadata,
    BaselineSnapshot,
)


class SnapshotStore:
    """Filesystem-based immutable snapshot storage.

    Storage layout:
        evaluation/baselines/store/
          index.json              # BaselineIndex
          <snapshot_id>.json      # Immutable snapshot
          active.json             # Copy of the active baseline snapshot
    """

    def __init__(self, storage_dir: str = "evaluation/baselines/store"):
        self._dir = Path(storage_dir)
        self._dir.mkdir(parents=True, exist_ok=True)
        self._index_path = self._dir / "index.json"
        self._active_path = self._dir / "active.json"

    def save(self, snapshot: BaselineSnapshot) -> BaselineMetadata:
        """Write an immutable snapshot to disk. Updates the index."""
        snapshot_path = self._dir / f"{snapshot.metadata.snapshot_id}.json"
        if snapshot_path.exists():
            raise FileExistsError(f"Snapshot {snapshot.metadata.snapshot_id} already exists — immutability violation")

        data = snapshot.model_dump(mode="json")
        with open(snapshot_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)

        index = self.load_index()
        index.snapshots.append(snapshot.metadata)
        index.updated_at = datetime.now(timezone.utc)
        self._save_index(index)

        return snapshot.metadata

    def load(self, snapshot_id: str) -> BaselineSnapshot | None:
        """Load a specific snapshot by ID."""
        snapshot_path = self._dir / f"{snapshot_id}.json"
        if not snapshot_path.exists():
            return None
        with open(snapshot_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return BaselineSnapshot(**data)

    def load_active(self) -> BaselineSnapshot | None:
        """Load the currently active (promoted) baseline."""
        if not self._active_path.exists():
            return None
        with open(self._active_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return BaselineSnapshot(**data)

    def set_active(self, snapshot: BaselineSnapshot) -> None:
        """Set a snapshot as the active baseline."""
        data = snapshot.model_dump(mode="json")
        with open(self._active_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)

        index = self.load_index()
        index.active_baseline_id = snapshot.metadata.snapshot_id
        index.updated_at = datetime.now(timezone.utc)
        self._save_index(index)

    def load_index(self) -> BaselineIndex:
        """Load the snapshot index."""
        if not self._index_path.exists():
            return BaselineIndex()
        with open(self._index_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return BaselineIndex(**data)

    def list_snapshots(self) -> list[BaselineMetadata]:
        """List all stored snapshot metadata."""
        index = self.load_index()
        return sorted(index.snapshots, key=lambda s: s.created_at, reverse=True)

    def compute_digest(self, report_path: str) -> str:
        """Compute SHA256 digest of a report file for integrity verification."""
        sha = hashlib.sha256()
        with open(report_path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                sha.update(chunk)
        return sha.hexdigest()

    def _save_index(self, index: BaselineIndex) -> None:
        data = index.model_dump(mode="json")
        with open(self._index_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
