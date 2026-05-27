"""Unit tests for Batch F: Federated Chaos Engineering."""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from chaos.federated.schemas import (
    CascadingFailureSimulation,
    DistributedRecoveryValidation,
    FederatedChaosReport,
    FederatedReplayManifest,
    FederatedReplayResult,
    FederationPartitionSimulation,
    GovernanceCorruptionSimulation,
    RegionOutageReplay,
)
from chaos.federated.region_outage import RegionOutageReplayer
from chaos.federated.partition import FederationPartitionSimulator
from chaos.federated.cascading import CascadingFailureSimulator
from chaos.federated.governance_corruption import GovernanceCorruptionSimulator
from chaos.federated.recovery_validation import DistributedRecoveryValidator
from chaos.federated.manifest import FederatedManifestParser
from chaos.federated.runner import FederatedChaosRunner
from chaos.federated.reporter import FederatedChaosReporter


# ---------------------------------------------------------------------------
# Schemas – defaults
# ---------------------------------------------------------------------------

class TestRegionOutageReplayDefaults:
    def test_defaults(self) -> None:
        replay = RegionOutageReplay(
            region="us-east-1",
            outage_type="full",
            duration_seconds=60.0,
            expected_recovery_behavior="failover",
        )
        assert replay.deterministic is True
        assert replay.affected_services == []
        assert replay.replay_id.startswith("ROR-")


class TestFederatedReplayResultVersion:
    def test_version_is_set(self) -> None:
        result = FederatedReplayResult(
            manifest_id="FRM-test",
            status="passed",
        )
        assert result.__version__ == "1.0.0"
        assert result.result_id.startswith("FRR-")


# ---------------------------------------------------------------------------
# Region Outage
# ---------------------------------------------------------------------------

class TestRegionOutageReplayer:
    def test_simulate_basic_outage(self) -> None:
        replayer = RegionOutageReplayer()
        replayer.clear()
        outage = replayer.simulate(
            region="eu-west-1",
            outage_type="partial",
            duration_seconds=30.0,
            affected_services=["svc-a", "svc-b"],
        )
        assert outage.region == "eu-west-1"
        assert outage.outage_type == "partial"
        assert outage.duration_seconds == 30.0
        assert outage.affected_services == ["svc-a", "svc-b"]
        assert "degradation" in outage.expected_recovery_behavior
        assert len(replayer.outages) == 1


# ---------------------------------------------------------------------------
# Partition
# ---------------------------------------------------------------------------

class TestFederationPartitionSimulator:
    def test_simulate_partition(self) -> None:
        sim = FederationPartitionSimulator()
        sim.clear()
        result = sim.simulate(
            partition_name="split-test",
            isolated_regions=["us-east-1"],
            connected_regions=["eu-west-1"],
            duration_seconds=45.0,
        )
        assert result.partition_name == "split-test"
        assert result.isolated_regions == ["us-east-1"]
        assert result.connected_regions == ["eu-west-1"]
        assert result.partition_duration_seconds == 45.0
        assert result.recovery_test_enabled is True
        assert "eventual-consistency" in result.expected_degradation


# ---------------------------------------------------------------------------
# Cascading
# ---------------------------------------------------------------------------

class TestCascadingFailureSimulator:
    def test_simulate_cascading(self) -> None:
        sim = CascadingFailureSimulator()
        sim.clear()
        result = sim.simulate(
            trigger_service="auth-svc",
            trigger_region="ap-southeast-1",
            cascade_path=["auth-svc", "db-proxy", "cache-layer"],
            failure_prob=0.75,
        )
        assert result.trigger_service == "auth-svc"
        assert result.trigger_region == "ap-southeast-1"
        assert result.failure_probability == 0.75
        assert result.blast_radius_services == 3
        assert result.mitigation_tested is False


# ---------------------------------------------------------------------------
# Governance Corruption
# ---------------------------------------------------------------------------

class TestGovernanceCorruptionSimulator:
    def test_simulate_corruption(self) -> None:
        sim = GovernanceCorruptionSimulator()
        sim.clear()
        result = sim.simulate(
            target_policy_id="pol-retention-7d",
            corruption_type="policy_delete",
            expected_detection=True,
        )
        assert result.target_policy_id == "pol-retention-7d"
        assert result.corruption_type == "policy_delete"
        assert result.expected_detection is True
        assert result.recovery_validated is False
        assert result.sim_id.startswith("GCS-")


# ---------------------------------------------------------------------------
# Recovery Validation
# ---------------------------------------------------------------------------

class TestDistributedRecoveryValidator:
    def test_validate_recovery(self) -> None:
        validator = DistributedRecoveryValidator()
        validator.clear()
        result = validator.validate(
            scenario_type="cascading",
            regions_tested=["us-east-1", "eu-west-1"],
            recovery_successful=True,
            recovery_time_seconds=12.5,
            gaps=["no-auto-retry-on-timeout"],
        )
        assert result.scenario_type == "cascading"
        assert result.recovery_successful is True
        assert result.recovery_time_seconds == 12.5
        assert result.gaps_found == ["no-auto-retry-on-timeout"]
        assert result.validation_id.startswith("DRV-")


# ---------------------------------------------------------------------------
# Manifest
# ---------------------------------------------------------------------------

class TestFederatedManifestParser:
    def test_create_manifest(self) -> None:
        parser = FederatedManifestParser()
        parser.clear()
        manifest = parser.create(
            scenario_type="full",
            regions=["us-east-1"],
            steps=[
                {"action": "outage", "region": "us-east-1", "outage_type": "full", "duration_seconds": 60},
            ],
        )
        assert manifest.scenario_type == "full"
        assert manifest.regions == ["us-east-1"]
        assert len(manifest.steps) == 1
        assert manifest.manifest_id.startswith("FRM-")

    def test_parse_yaml_file(self) -> None:
        parser = FederatedManifestParser()
        parser.clear()
        yaml_content = """\
scenario_type: sample
regions:
  - us-east-1
  - eu-west-1
deterministic: false
steps:
  - action: outage
    region: us-east-1
    outage_type: partial
    duration_seconds: 30
"""
        with tempfile.NamedTemporaryFile(
            mode="w", suffix=".yaml", delete=False
        ) as tf:
            tf.write(yaml_content)
            tmp_path = tf.name

        try:
            manifest = parser.parse_yaml(tmp_path)
            assert manifest.scenario_type == "sample"
            assert manifest.regions == ["us-east-1", "eu-west-1"]
            assert manifest.deterministic is False
            assert len(manifest.steps) == 1
            assert manifest.steps[0]["action"] == "outage"
        finally:
            os.unlink(tmp_path)


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

class TestFederatedChaosRunner:
    def test_run_manifest_all_passing(self) -> None:
        runner = FederatedChaosRunner()
        manifest = FederatedReplayManifest(
            scenario_type="chaos",
            regions=["us-east-1"],
            steps=[
                {"action": "outage", "region": "us-east-1", "outage_type": "full", "duration_seconds": 30},
                {"action": "partition", "partition_name": "p1", "isolated_regions": ["us-east-1"], "connected_regions": ["eu-west-1"], "duration_seconds": 20},
                {"action": "cascading", "trigger_service": "svc", "trigger_region": "us-east-1"},
                {"action": "governance", "target_policy_id": "pol-1", "corruption_type": "version_rollback"},
                {"action": "recovery", "scenario_type": "region_outage", "regions_tested": ["us-east-1"], "recovery_successful": True},
            ],
        )
        result = runner.run_manifest(manifest)
        assert result.status == "passed"
        assert result.steps_executed == 5
        assert result.steps_passed == 5
        assert result.failures == []

    def test_run_all_multiple_manifests(self) -> None:
        runner = FederatedChaosRunner()
        m1 = FederatedReplayManifest(
            scenario_type="type-a",
            regions=["us-east-1"],
            steps=[{"action": "outage", "region": "us-east-1", "outage_type": "full", "duration_seconds": 10}],
        )
        m2 = FederatedReplayManifest(
            scenario_type="type-b",
            regions=["eu-west-1"],
            steps=[{"action": "outage", "region": "eu-west-1", "outage_type": "partial", "duration_seconds": 20}],
        )
        results = runner.run_all([m1, m2])
        assert len(results) == 2
        assert all(r.status == "passed" for r in results)


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestFederatedChaosReporter:
    def test_export_json(self) -> None:
        report = FederatedChaosReport(
            summary="All tests passed.",
            overall_result="resilient",
            outage_replays=[
                RegionOutageReplay(
                    region="us-east-1",
                    outage_type="full",
                    duration_seconds=60.0,
                    expected_recovery_behavior="failover",
                )
            ],
        )
        json_str = FederatedChaosReporter.export_json(report)
        data = json.loads(json_str)
        assert data["overall_result"] == "resilient"
        assert data["summary"] == "All tests passed."
        assert len(data["outage_replays"]) == 1
        assert data["outage_replays"][0]["region"] == "us-east-1"

    def test_export_markdown(self) -> None:
        report = FederatedChaosReport(
            summary="Minimal report.",
            overall_result="vulnerable",
            governance_sims=[
                GovernanceCorruptionSimulation(
                    target_policy_id="pol-x",
                    corruption_type="signature_strip",
                    expected_detection=False,
                    recovery_validated=True,
                )
            ],
            replay_results=[
                FederatedReplayResult(
                    manifest_id="FRM-test",
                    status="failed",
                    steps_executed=3,
                    steps_passed=1,
                    failures=[{"step": 2, "error": "timeout"}],
                )
            ],
        )
        md = FederatedChaosReporter.export_markdown(report)
        assert "# Federated Chaos Engineering Report" in md
        assert "`vulnerable`" in md
        assert "Minimal report." in md
        assert "pol-x" in md
        assert "signature_strip" in md
        assert "**failed**" in md
        assert "1" in md
