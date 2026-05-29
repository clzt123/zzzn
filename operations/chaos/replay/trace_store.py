"""chaos/replay/trace_store — immutable trace storage (SnapshotStore pattern)"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

from operations.chaos.replay.schemas import ExecutionTrace


class TraceStore:
    """Immutable JSON file storage for execution traces with SHA256 integrity."""

    def __init__(self, storage_dir: str = "chaos/replays/traces") -> None:
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        self._index_path = self.storage_dir / "index.json"
        self._load_index()

    def _load_index(self) -> None:
        if self._index_path.exists():
            self._index = json.loads(self._index_path.read_text(encoding="utf-8"))
        else:
            self._index: dict[str, str] = {}
            self._save_index()

    def _save_index(self) -> None:
        self._index_path.write_text(json.dumps(self._index, indent=2), encoding="utf-8")

    def _digest(self, trace: ExecutionTrace) -> str:
        raw = f"{trace.trace_id}|{trace.incident_id}|{trace.timestamp.isoformat()}|{trace.step}|{trace.action}"
        return hashlib.sha256(raw.encode()).hexdigest()[:16]

    def save(self, trace: ExecutionTrace) -> str:
        digest = self._digest(trace)
        if digest in self._index:
            raise FileExistsError(f"Trace with digest {digest} already stored")
        file_path = self.storage_dir / f"{digest}.json"
        file_path.write_text(trace.model_dump_json(indent=2), encoding="utf-8")
        self._index[digest] = str(file_path)
        self._save_index()
        return digest

    def load(self, digest: str) -> ExecutionTrace | None:
        if digest not in self._index:
            return None
        path = Path(self._index[digest])
        if not path.exists():
            return None
        data = json.loads(path.read_text(encoding="utf-8"))
        return ExecutionTrace(**data)

    def list_traces(self) -> list[str]:
        return list(self._index.keys())

    def get_by_incident(self, incident_id: str) -> list[ExecutionTrace]:
        traces: list[ExecutionTrace] = []
        for digest in self._index:
            trace = self.load(digest)
            if trace and trace.incident_id == incident_id:
                traces.append(trace)
        traces.sort(key=lambda t: (t.timestamp, t.step))
        return traces
