"""chaos/replay/runner — orchestrates all chaos replay scenarios"""

from __future__ import annotations

import uuid
from datetime import datetime

from operations.chaos.replay.schemas import ReplayManifest, ReplayReport, ReplayResult
from operations.chaos.replay.incident_replay import IncidentReplayer
from operations.chaos.replay.sse_replay import SSEReplayer
from operations.chaos.replay.orchestrator_recovery import OrchestratorRecoveryReplayer
from operations.chaos.replay.mes_outage import MESOutageReplayer
from operations.chaos.replay.queue_congestion import QueueCongestionReplayer
from operations.chaos.replay.vendor_timeout import VendorTimeoutReplayer


class ReplayRunner:
    """Orchestrates all chaos replay scenarios against a manifest."""

    def __init__(self) -> None:
        self.incident_replayer = IncidentReplayer()
        self.sse_replayer = SSEReplayer()
        self.orchestrator_replayer = OrchestratorRecoveryReplayer()
        self.mes_replayer = MESOutageReplayer()
        self.queue_replayer = QueueCongestionReplayer()
        self.vendor_replayer = VendorTimeoutReplayer()

    def run(self, manifest: ReplayManifest) -> ReplayReport:
        results: list[ReplayResult] = []

        # Run each replay scenario
        results.append(self.incident_replayer.replay(manifest.traces))
        results.append(self.sse_replayer.replay(manifest.sse_steps))
        results.append(self.orchestrator_replayer.replay(manifest.orchestrator_faults))
        results.append(self.mes_replayer.replay(manifest.mes_outages))
        results.append(self.queue_replayer.replay(manifest.queue_congestions))
        results.append(self.vendor_replayer.replay(manifest.vendor_timeouts))

        total = len(results)
        passed = sum(1 for r in results if r.passed)
        failed = total - passed

        if failed == 0:
            verdict = "pass"
        elif passed == 0:
            verdict = "fail"
        else:
            verdict = "partial"

        report_id = f"REPLAY-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return ReplayReport(
            report_id=report_id,
            manifest=manifest,
            results=results,
            total_scenarios=total,
            passed_scenarios=passed,
            failed_scenarios=failed,
            overall_verdict=verdict,
        )
