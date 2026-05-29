"""Federated chaos runner that orchestrates all simulators."""

from __future__ import annotations

import threading
from typing import Optional

from operations.chaos.federated.region_outage import RegionOutageReplayer
from operations.chaos.federated.partition import FederationPartitionSimulator
from operations.chaos.federated.cascading import CascadingFailureSimulator
from operations.chaos.federated.governance_corruption import GovernanceCorruptionSimulator
from operations.chaos.federated.recovery_validation import DistributedRecoveryValidator
from operations.chaos.federated.manifest import FederatedManifestParser
from operations.chaos.federated.schemas import (
    FederatedReplayManifest,
    FederatedReplayResult,
)


class FederatedChaosRunner:
    """Orchestrates execution of a federated chaos manifest.

    Creates all five simulators, a manifest parser, and a recovery
    validator on initialisation.
    """

    _instance: Optional[FederatedChaosRunner] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._region_outage = RegionOutageReplayer()
        self._partition = FederationPartitionSimulator()
        self._cascading = CascadingFailureSimulator()
        self._governance = GovernanceCorruptionSimulator()
        self._recovery = DistributedRecoveryValidator()
        self._manifest_parser = FederatedManifestParser()

    # -- singleton -----------------------------------------------------------

    @classmethod
    def get_instance(cls) -> FederatedChaosRunner:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    # -- public API ----------------------------------------------------------

    def run_manifest(self, manifest: FederatedReplayManifest) -> FederatedReplayResult:
        """Execute all steps in a single manifest and return a result."""
        steps_executed = 0
        steps_passed = 0
        failures: list[dict] = []

        for idx, step in enumerate(manifest.steps):
            try:
                action = step.get("action", "")
                if action == "outage":
                    self._region_outage.simulate(
                        region=step.get("region", manifest.regions[0] if manifest.regions else "unknown"),
                        outage_type=step.get("outage_type", "full"),
                        duration_seconds=float(step.get("duration_seconds", 60)),
                        affected_services=step.get("affected_services"),
                    )
                elif action == "partition":
                    self._partition.simulate(
                        partition_name=step.get("partition_name", f"partition-{idx}"),
                        isolated_regions=step.get("isolated_regions", []),
                        connected_regions=step.get("connected_regions", []),
                        duration_seconds=float(step.get("duration_seconds", 60)),
                    )
                elif action == "cascading":
                    self._cascading.simulate(
                        trigger_service=step.get("trigger_service", "unknown"),
                        trigger_region=step.get("trigger_region", "unknown"),
                        cascade_path=step.get("cascade_path"),
                        failure_prob=float(step.get("failure_prob", 0.5)),
                    )
                elif action == "governance":
                    self._governance.simulate(
                        target_policy_id=step.get("target_policy_id", "unknown"),
                        corruption_type=step.get("corruption_type", "version_rollback"),
                        expected_detection=bool(step.get("expected_detection", True)),
                    )
                elif action == "recovery":
                    self._recovery.validate(
                        scenario_type=step.get("scenario_type", "region_outage"),
                        regions_tested=step.get("regions_tested", manifest.regions),
                        recovery_successful=bool(step.get("recovery_successful", False)),
                        recovery_time_seconds=float(step.get("recovery_time_seconds", 0)),
                        gaps=step.get("gaps"),
                    )
                else:
                    failures.append({"step": idx, "error": f"Unknown action: {action}"})
                    steps_executed += 1
                    continue

                steps_executed += 1
                steps_passed += 1

            except Exception as exc:
                failures.append({"step": idx, "error": str(exc)})
                steps_executed += 1

        # Determine overall status
        if not failures:
            status = "passed"
        elif steps_passed == 0:
            status = "failed"
        elif steps_passed > 0 and failures:
            status = "partial"
        else:
            status = "aborted"

        result = FederatedReplayResult(
            manifest_id=manifest.manifest_id,
            status=status,  # type: ignore[arg-type]
            steps_executed=steps_executed,
            steps_passed=steps_passed,
            failures=failures,
        )
        return result

    def run_all(self, manifests: list[FederatedReplayManifest]) -> list[FederatedReplayResult]:
        """Execute multiple manifests sequentially and return their results."""
        results: list[FederatedReplayResult] = []
        for manifest in manifests:
            result = self.run_manifest(manifest)
            results.append(result)
        return results

    # -- accessors -----------------------------------------------------------

    @property
    def region_outage(self) -> RegionOutageReplayer:
        return self._region_outage

    @property
    def partition(self) -> FederationPartitionSimulator:
        return self._partition

    @property
    def cascading(self) -> CascadingFailureSimulator:
        return self._cascading

    @property
    def governance(self) -> GovernanceCorruptionSimulator:
        return self._governance

    @property
    def recovery(self) -> DistributedRecoveryValidator:
        return self._recovery

    @property
    def manifest_parser(self) -> FederatedManifestParser:
        return self._manifest_parser
