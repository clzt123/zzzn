"""tests/unit/test_chaos_replay.py — tests for chaos replay framework"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime

import pytest

from chaos.replay.schemas import (
    ExecutionTrace,
    MESOutageSpec,
    OrchestratorFaultSpec,
    QueueCongestionSpec,
    ReplayManifest,
    ReplayReport,
    ReplayResult,
    SSEReplayStep,
    VendorTimeoutSpec,
)
from chaos.replay.trace_store import TraceStore
from chaos.replay.manifest import ManifestParser
from chaos.replay.incident_replay import IncidentReplayer
from chaos.replay.sse_replay import SSEReplayer
from chaos.replay.orchestrator_recovery import OrchestratorRecoveryReplayer
from chaos.replay.mes_outage import MESOutageReplayer
from chaos.replay.queue_congestion import QueueCongestionReplayer
from chaos.replay.vendor_timeout import VendorTimeoutReplayer
from chaos.replay.runner import ReplayRunner
from chaos.replay.reporter import ReplayReporter


def _make_trace(**kwargs):
    defaults = {
        "trace_id": "TRACE-001",
        "incident_id": "INC-001",
        "timestamp": datetime.utcnow(),
        "step": 1,
        "action": "sse_connect",
        "service": "api",
    }
    defaults.update(kwargs)
    return ExecutionTrace(**defaults)


def _make_manifest():
    return ReplayManifest(
        manifest_id="MAN-TEST-001",
        incident_name="test-incident",
        description="Test manifest",
        traces=[_make_trace()],
        sse_steps=[
            SSEReplayStep(
                step=1,
                event_type="connected",
                data={"conn": "1"},
                expected_response={"conn": "1"},
            )
        ],
        orchestrator_faults=[
            OrchestratorFaultSpec(
                fault_id="F1",
                fault_type="process_crash",
                target_service="orchestrator",
                injection_point="after_tool_invoke",
                expected_recovery_behavior="restart within 5s",
            )
        ],
        mes_outages=[
            MESOutageSpec(
                outage_id="O1",
                outage_type="full_outage",
                duration_seconds=60,
                expected_fallback="cached_response",
            )
        ],
        queue_congestions=[
            QueueCongestionSpec(
                congestion_id="C1",
                queue_name="analysis-queue",
                congestion_type="depth_spike",
                target_depth=1000,
                expected_backpressure_behavior="throttle producer",
            )
        ],
        vendor_timeouts=[
            VendorTimeoutSpec(
                timeout_id="T1",
                vendor_name="anthropic",
                timeout_type="read_timeout",
                timeout_ms=30000,
                expected_circuit_breaker=True,
                expected_fallback="error_response",
            )
        ],
    )


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestReplaySchemas:
    def test_execution_trace_defaults(self):
        trace = ExecutionTrace(
            trace_id="T1",
            incident_id="I1",
            timestamp=datetime.utcnow(),
            action="test",
        )
        assert trace.error is None
        assert trace.duration_ms == 0.0
        assert trace.input_data == {}

    def test_replay_result_defaults(self):
        result = ReplayResult(
            scenario_id="S1",
            scenario_type="test",
            passed=True,
            expected_behavior="expected",
            actual_behavior="actual",
        )
        assert result.errors == []
        assert result.metrics == {}

    def test_replay_manifest_version(self):
        manifest = ReplayManifest(manifest_id="M1", incident_name="test")
        assert manifest.__version__ == "1.0.0"

    def test_replay_report_version(self):
        report = ReplayReport(report_id="R1")
        assert report.__version__ == "1.0.0"

    def test_orchestrator_fault_spec(self):
        fault = OrchestratorFaultSpec(
            fault_id="F1",
            fault_type="process_crash",
            target_service="orch",
            injection_point="after_tool",
            expected_recovery_behavior="restart",
        )
        assert fault.recovery_timeout_ms == 30000


# ---------------------------------------------------------------------------
# Trace Store
# ---------------------------------------------------------------------------

class TestTraceStore:
    def test_save_and_load(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = TraceStore(storage_dir=tmpdir)
            trace = _make_trace()
            digest = store.save(trace)
            loaded = store.load(digest)
            assert loaded is not None
            assert loaded.trace_id == "TRACE-001"

    def test_duplicate_save_raises(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = TraceStore(storage_dir=tmpdir)
            trace = _make_trace()
            store.save(trace)
            with pytest.raises(FileExistsError):
                store.save(trace)

    def test_list_traces(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = TraceStore(storage_dir=tmpdir)
            trace = _make_trace()
            store.save(trace)
            assert len(store.list_traces()) == 1

    def test_get_by_incident(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            store = TraceStore(storage_dir=tmpdir)
            t1 = _make_trace(trace_id="T1", incident_id="INC-A")
            t2 = _make_trace(trace_id="T2", incident_id="INC-B")
            store.save(t1)
            store.save(t2)
            results = store.get_by_incident("INC-A")
            assert len(results) == 1
            assert results[0].trace_id == "T1"


# ---------------------------------------------------------------------------
# Manifest Parser
# ---------------------------------------------------------------------------

class TestManifestParser:
    def test_parse_sample_yaml(self):
        parser = ManifestParser()
        sample_path = "samples/replay/incident_manifest_sample.yaml"
        manifest = parser.parse(sample_path)
        assert manifest.manifest_id == "MANIFEST-SAMPLE-001"
        assert manifest.incident_name == "SSE Connection Storm"
        assert len(manifest.traces) == 3
        assert len(manifest.sse_steps) == 3
        assert len(manifest.orchestrator_faults) == 1
        assert len(manifest.mes_outages) == 1
        assert len(manifest.queue_congestions) == 1
        assert len(manifest.vendor_timeouts) == 1

    def test_parse_nonexistent_file(self):
        parser = ManifestParser()
        with pytest.raises(FileNotFoundError):
            parser.parse("nonexistent.yaml")


# ---------------------------------------------------------------------------
# Incident Replayer
# ---------------------------------------------------------------------------

class TestIncidentReplayer:
    def test_empty_traces(self):
        replayer = IncidentReplayer()
        result = replayer.replay([])
        assert result.passed
        assert "no traces" in result.expected_behavior

    def test_successful_replay(self):
        replayer = IncidentReplayer()
        traces = [
            _make_trace(trace_id="T1", step=1),
            _make_trace(trace_id="T2", step=2),
        ]
        result = replayer.replay(traces)
        assert result.passed

    def test_trace_with_error(self):
        replayer = IncidentReplayer()
        traces = [
            _make_trace(trace_id="T1", step=1, error="connection refused"),
        ]
        result = replayer.replay(traces)
        assert not result.passed


# ---------------------------------------------------------------------------
# SSE Replayer
# ---------------------------------------------------------------------------

class TestSSEReplayer:
    def test_empty_steps(self):
        replayer = SSEReplayer()
        result = replayer.replay([])
        assert result.passed

    def test_matching_steps(self):
        replayer = SSEReplayer()
        steps = [
            SSEReplayStep(
                step=1,
                event_type="connected",
                data={"conn": "1"},
                expected_response={"conn": "1"},
            ),
        ]
        result = replayer.replay(steps)
        assert result.passed

    def test_mismatch_steps(self):
        replayer = SSEReplayer()
        steps = [
            SSEReplayStep(
                step=1,
                event_type="connected",
                data={"conn": "1"},
                expected_response={"conn": "2"},
            ),
        ]
        result = replayer.replay(steps)
        assert not result.passed


# ---------------------------------------------------------------------------
# Orchestrator Recovery Replayer
# ---------------------------------------------------------------------------

class TestOrchestratorRecoveryReplayer:
    def test_empty_faults(self):
        replayer = OrchestratorRecoveryReplayer()
        result = replayer.replay([])
        assert result.passed

    def test_valid_faults(self):
        replayer = OrchestratorRecoveryReplayer()
        faults = [
            OrchestratorFaultSpec(
                fault_id="F1",
                fault_type="process_crash",
                target_service="orch",
                injection_point="after_tool",
                expected_recovery_behavior="restart",
            ),
        ]
        result = replayer.replay(faults)
        assert result.passed

    def test_missing_recovery_behavior(self):
        replayer = OrchestratorRecoveryReplayer()
        faults = [
            OrchestratorFaultSpec(
                fault_id="F1",
                fault_type="process_crash",
                target_service="orch",
                injection_point="after_tool",
                expected_recovery_behavior="",
            ),
        ]
        result = replayer.replay(faults)
        assert not result.passed


# ---------------------------------------------------------------------------
# MES Outage Replayer
# ---------------------------------------------------------------------------

class TestMESOutageReplayer:
    def test_empty_outages(self):
        replayer = MESOutageReplayer()
        result = replayer.replay([])
        assert result.passed

    def test_valid_outages(self):
        replayer = MESOutageReplayer()
        outages = [
            MESOutageSpec(
                outage_id="O1",
                outage_type="full_outage",
                expected_fallback="cached_response",
            ),
        ]
        result = replayer.replay(outages)
        assert result.passed

    def test_missing_fallback(self):
        replayer = MESOutageReplayer()
        outages = [
            MESOutageSpec(
                outage_id="O1",
                outage_type="full_outage",
                expected_fallback="",
            ),
        ]
        result = replayer.replay(outages)
        assert not result.passed


# ---------------------------------------------------------------------------
# Queue Congestion Replayer
# ---------------------------------------------------------------------------

class TestQueueCongestionReplayer:
    def test_empty_congestions(self):
        replayer = QueueCongestionReplayer()
        result = replayer.replay([])
        assert result.passed

    def test_valid_congestions(self):
        replayer = QueueCongestionReplayer()
        congestions = [
            QueueCongestionSpec(
                congestion_id="C1",
                queue_name="analysis-queue",
                congestion_type="depth_spike",
                expected_backpressure_behavior="throttle",
            ),
        ]
        result = replayer.replay(congestions)
        assert result.passed

    def test_missing_behavior(self):
        replayer = QueueCongestionReplayer()
        congestions = [
            QueueCongestionSpec(
                congestion_id="C1",
                queue_name="analysis-queue",
                congestion_type="depth_spike",
                expected_backpressure_behavior="",
            ),
        ]
        result = replayer.replay(congestions)
        assert not result.passed


# ---------------------------------------------------------------------------
# Vendor Timeout Replayer
# ---------------------------------------------------------------------------

class TestVendorTimeoutReplayer:
    def test_empty_timeouts(self):
        replayer = VendorTimeoutReplayer()
        result = replayer.replay([])
        assert result.passed

    def test_valid_timeouts(self):
        replayer = VendorTimeoutReplayer()
        timeouts = [
            VendorTimeoutSpec(
                timeout_id="T1",
                vendor_name="anthropic",
                timeout_type="read_timeout",
                timeout_ms=30000,
                expected_circuit_breaker=True,
                expected_fallback="error_response",
            ),
        ]
        result = replayer.replay(timeouts)
        assert result.passed

    def test_missing_fallback(self):
        replayer = VendorTimeoutReplayer()
        timeouts = [
            VendorTimeoutSpec(
                timeout_id="T1",
                vendor_name="anthropic",
                timeout_type="read_timeout",
                expected_fallback="",
            ),
        ]
        result = replayer.replay(timeouts)
        assert not result.passed


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

class TestReplayRunner:
    def test_run_all_pass(self):
        runner = ReplayRunner()
        manifest = _make_manifest()
        report = runner.run(manifest)
        assert report.total_scenarios == 6
        assert report.passed_scenarios == 6
        assert report.overall_verdict == "pass"

    def test_run_empty_manifest(self):
        runner = ReplayRunner()
        manifest = ReplayManifest(manifest_id="M1", incident_name="empty")
        report = runner.run(manifest)
        assert report.total_scenarios == 6
        # All empty scenarios should pass
        assert report.passed_scenarios == 6

    def test_run_with_failure(self):
        runner = ReplayRunner()
        manifest = ReplayManifest(
            manifest_id="M1",
            incident_name="partial-failure",
            sse_steps=[
                SSEReplayStep(
                    step=1,
                    event_type="connected",
                    data={"conn": "1"},
                    expected_response={"conn": "2"},
                )
            ],
        )
        report = runner.run(manifest)
        assert report.failed_scenarios == 1
        assert report.overall_verdict == "partial"


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestReplayReporter:
    def test_export_json(self):
        report = ReplayReport(report_id="REPLAY-TEST-001")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ReplayReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "REPLAY-TEST-001"

    def test_export_markdown(self):
        report = ReplayReport(
            report_id="REPLAY-TEST-002",
            summary="All chaos scenarios passed.",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ReplayReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "REPLAY-TEST-002" in content
            assert "All chaos scenarios passed" in content

    def test_export_with_results(self):
        report = ReplayReport(
            report_id="REPLAY-TEST-003",
            results=[
                ReplayResult(
                    scenario_id="S1",
                    scenario_type="test",
                    passed=False,
                    expected_behavior="pass",
                    actual_behavior="fail",
                    errors=["something went wrong"],
                )
            ],
            failed_scenarios=1,
            total_scenarios=1,
            overall_verdict="fail",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = ReplayReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "something went wrong" in content
            assert "FAIL" in content
