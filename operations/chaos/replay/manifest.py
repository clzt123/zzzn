"""chaos/replay/manifest — YAML manifest parser and validator"""

from __future__ import annotations

from pathlib import Path

import yaml

from operations.chaos.replay.schemas import (
    ExecutionTrace,
    MESOutageSpec,
    OrchestratorFaultSpec,
    QueueCongestionSpec,
    ReplayManifest,
    SSEReplayStep,
    VendorTimeoutSpec,
)


class ManifestParser:
    """Parses and validates YAML chaos replay manifests."""

    def parse(self, file_path: str) -> ReplayManifest:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"Manifest not found: {file_path}")

        raw = yaml.safe_load(path.read_text(encoding="utf-8"))
        return self._build_manifest(raw)

    def _build_manifest(self, raw: dict) -> ReplayManifest:
        traces = [
            ExecutionTrace(**t)
            for t in raw.get("traces", [])
        ]
        sse_steps = [
            SSEReplayStep(**s)
            for s in raw.get("sse_steps", [])
        ]
        orchestrator_faults = [
            OrchestratorFaultSpec(**f)
            for f in raw.get("orchestrator_faults", [])
        ]
        mes_outages = [
            MESOutageSpec(**o)
            for o in raw.get("mes_outages", [])
        ]
        queue_congestions = [
            QueueCongestionSpec(**c)
            for c in raw.get("queue_congestions", [])
        ]
        vendor_timeouts = [
            VendorTimeoutSpec(**v)
            for v in raw.get("vendor_timeouts", [])
        ]

        return ReplayManifest(
            manifest_id=raw.get("manifest_id", f"MANIFEST-{Path(raw.get('incident_name', 'unknown')).name}"),
            incident_name=raw.get("incident_name", "unknown"),
            description=raw.get("description", ""),
            traces=traces,
            sse_steps=sse_steps,
            orchestrator_faults=orchestrator_faults,
            mes_outages=mes_outages,
            queue_congestions=queue_congestions,
            vendor_timeouts=vendor_timeouts,
        )
