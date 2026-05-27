"""tests/evaluation/test_baselines.py — baseline schemas + store + manager + diff tests"""
import pytest
from evaluation.baselines.schemas import (
    BaselineIndex,
    BaselineMetadata,
    BaselineSnapshot,
    DriftMetric,
    DriftReport,
    PromoteResult,
    TrendDirection,
)
from evaluation.baselines.store import SnapshotStore
from evaluation.baselines.manager import BaselineManager
from evaluation.baselines.diff import (
    _classify_trend,
    _compute_drift_metric,
    _linear_regression_slope,
    compute_drift,
)
from evaluation.schemas import (
    AggregateCalibration,
    BenchmarkReport,
)


# ── Schemas ──────────────────────────────────────────────────────

class TestBaselineMetadata:
    def test_valid_metadata(self):
        meta = BaselineMetadata(snapshot_id="v1.0.0-20260527-abcd1234", version="1.0.0")
        assert meta.snapshot_id == "v1.0.0-20260527-abcd1234"
        assert meta.version == "1.0.0"
        assert meta.git_commit == ""
        assert meta.predecessor is None

    def test_metadata_with_predecessor(self):
        meta = BaselineMetadata(
            snapshot_id="v1.0.1-20260527-efgh5678",
            version="1.0.1",
            predecessor="v1.0.0-20260527-abcd1234",
        )
        assert meta.predecessor == "v1.0.0-20260527-abcd1234"

    def test_metadata_defaults(self):
        meta = BaselineMetadata(snapshot_id="test", version="1.0.0")
        assert meta.description == ""
        assert meta.report_reference == ""
        assert meta.schema_version == "1.0.0"


class TestBaselineSnapshot:
    def test_valid_snapshot(self):
        meta = BaselineMetadata(snapshot_id="v1.0.0-test", version="1.0.0")
        snap = BaselineSnapshot(
            metadata=meta, pass_rate=0.9,
            aggregate_hallucination_score=0.1, aggregate_citation_score=0.8,
            calibration_ece=0.05, calibration_mce=0.12,
        )
        assert snap.metadata.snapshot_id == "v1.0.0-test"
        assert snap.pass_rate == 0.9
        assert 0.0 <= snap.aggregate_hallucination_score <= 1.0
        assert 0.0 <= snap.aggregate_citation_score <= 1.0

    def test_snapshot_with_regression_data(self):
        meta = BaselineMetadata(snapshot_id="v1.0.0-test", version="1.0.0")
        snap = BaselineSnapshot(
            metadata=meta, pass_rate=0.85,
            aggregate_hallucination_score=0.15, aggregate_citation_score=0.72,
            calibration_ece=0.06, calibration_mce=0.14,
            regression_vs_previous={"detected": True, "degraded_metrics": []},
        )
        assert snap.regression_vs_previous is not None
        assert snap.regression_vs_previous["detected"] is True


class TestBaselineIndex:
    def test_empty_index(self):
        index = BaselineIndex()
        assert index.snapshots == []
        assert index.active_baseline_id is None

    def test_index_with_snapshots(self):
        meta = BaselineMetadata(snapshot_id="v1.0.0-test", version="1.0.0")
        index = BaselineIndex(snapshots=[meta], active_baseline_id="v1.0.0-test")
        assert len(index.snapshots) == 1
        assert index.active_baseline_id == "v1.0.0-test"


class TestDriftReport:
    def test_empty_drift_report(self):
        report = DriftReport()
        assert report.baseline_range == ("", "")
        assert report.span_count == 0

    def test_drift_report_with_metrics(self):
        metric = DriftMetric(metric_name="pass_rate", values=[0.8, 0.85], labels=["a", "b"])
        report = DriftReport(
            baseline_range=("a", "b"), span_count=2,
            metrics={"pass_rate": metric},
            trends={"pass_rate": TrendDirection.IMPROVING},
        )
        assert report.baseline_range == ("a", "b")
        assert report.trends["pass_rate"] == TrendDirection.IMPROVING


class TestPromoteResult:
    def test_successful_promotion(self):
        result = PromoteResult(
            snapshot_id="v1.0.0-test", previous_active_id="v0.9.0-old",
            gates_passed=True, message="promoted",
        )
        assert result.gates_passed is True
        assert result.previous_active_id == "v0.9.0-old"

    def test_blocked_promotion(self):
        result = PromoteResult(
            snapshot_id="v1.0.0-test", gates_passed=False,
            approval_required=True, message="blocked by regression",
        )
        assert result.gates_passed is False
        assert result.approval_required is True


# ── SnapshotStore ─────────────────────────────────────────────────

class TestSnapshotStore:
    def setup_method(self):
        import tempfile
        self.tmpdir = tempfile.mkdtemp(prefix="baseline_test_")
        self.store = SnapshotStore(storage_dir=self.tmpdir)

    def teardown_method(self):
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _make_snapshot(self, snapshot_id="v1.0.0-test", pass_rate=0.9):
        meta = BaselineMetadata(snapshot_id=snapshot_id, version="1.0.0")
        return BaselineSnapshot(
            metadata=meta, pass_rate=pass_rate,
            aggregate_hallucination_score=0.1, aggregate_citation_score=0.8,
            calibration_ece=0.05, calibration_mce=0.12,
        )

    def test_save_and_load(self):
        snap = self._make_snapshot()
        meta = self.store.save(snap)
        assert meta.snapshot_id == "v1.0.0-test"

        loaded = self.store.load("v1.0.0-test")
        assert loaded is not None
        assert loaded.pass_rate == 0.9

    def test_save_same_id_twice_raises(self):
        snap = self._make_snapshot()
        self.store.save(snap)
        with pytest.raises(Exception):
            self.store.save(snap)

    def test_load_nonexistent(self):
        assert self.store.load("nonexistent") is None

    def test_load_active_initially_none(self):
        assert self.store.load_active() is None

    def test_set_active_and_load(self):
        snap = self._make_snapshot()
        self.store.save(snap)
        self.store.set_active(snap)

        active = self.store.load_active()
        assert active is not None
        assert active.metadata.snapshot_id == "v1.0.0-test"

    def test_index_updated_on_save(self):
        snap = self._make_snapshot("v1.0.0-a")
        self.store.save(snap)
        index = self.store.load_index()
        assert len(index.snapshots) == 1

        snap2 = self._make_snapshot("v1.0.0-b")
        self.store.save(snap2)
        index = self.store.load_index()
        assert len(index.snapshots) == 2

    def test_index_active_id_updated_on_set_active(self):
        snap = self._make_snapshot()
        self.store.save(snap)
        self.store.set_active(snap)

        index = self.store.load_index()
        assert index.active_baseline_id == "v1.0.0-test"

    def test_list_snapshots_newest_first(self):
        snap1 = self._make_snapshot("v1.0.0-older")
        snap2 = self._make_snapshot("v1.0.0-newer")
        self.store.save(snap1)
        self.store.save(snap2)

        snapshots = self.store.list_snapshots()
        assert snapshots[0].snapshot_id == "v1.0.0-newer"

    def test_compute_digest(self):
        import tempfile, os
        fd, path = tempfile.mkstemp(suffix=".json")
        os.close(fd)
        with open(path, "w") as f:
            f.write("test content")
        digest = self.store.compute_digest(path)
        assert len(digest) == 64
        assert all(c in "0123456789abcdef" for c in digest)
        os.unlink(path)


# ── Baseline Manager ──────────────────────────────────────────────

class TestBaselineManager:
    def setup_method(self):
        import tempfile
        self.tmpdir = tempfile.mkdtemp(prefix="baseline_mgr_")
        store = SnapshotStore(storage_dir=self.tmpdir)
        self.mgr = BaselineManager(store=store)

    def teardown_method(self):
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def _make_report(self, rid="R1", pass_rate=0.9, hallu=0.1, cit=0.8, ece=0.05):
        return BenchmarkReport(
            report_id=rid,
            total_cases=20, passed_cases=int(pass_rate * 20),
            failed_cases=20 - int(pass_rate * 20),
            pass_rate=pass_rate,
            aggregate_hallucination_score=hallu,
            aggregate_citation_score=cit,
            aggregate_calibration=AggregateCalibration(ece=ece, mce=ece * 2),
        )

    def test_snapshot_creation(self):
        report = self._make_report()
        meta = self.mgr.snapshot(report, version="1.0.0", description="Initial baseline")
        assert meta.version == "1.0.0"
        assert meta.description == "Initial baseline"
        assert meta.report_reference == "R1"

    def test_snapshot_predecessor_auto_set(self):
        meta1 = self.mgr.snapshot(self._make_report("R1"), version="1.0.0")
        meta2 = self.mgr.snapshot(self._make_report("R2"), version="1.0.1")
        assert meta2.predecessor == meta1.snapshot_id

    def test_promote_first_snapshot(self):
        report = self._make_report()
        meta = self.mgr.snapshot(report, version="1.0.0")
        result = self.mgr.promote(meta.snapshot_id)
        assert result.gates_passed is True
        assert self.mgr.load_active() is not None

    def test_promote_nonexistent(self):
        result = self.mgr.promote("nonexistent-id")
        assert result.gates_passed is False
        assert "not found" in result.message

    def test_rollback(self):
        report = self._make_report("R1", pass_rate=0.85)
        meta1 = self.mgr.snapshot(report, version="1.0.0")

        report2 = self._make_report("R2", pass_rate=0.90)
        meta2 = self.mgr.snapshot(report2, version="1.1.0")
        self.mgr.promote(meta2.snapshot_id, force=True)

        result = self.mgr.rollback(meta1.snapshot_id)
        assert result.snapshot_id == meta1.snapshot_id
        active = self.mgr.load_active()
        assert active.metadata.snapshot_id == meta1.snapshot_id

    def test_drift_analysis_insufficient_data(self):
        report = self._make_report()
        self.mgr.snapshot(report, version="1.0.0")
        drift = self.mgr.drift_analysis(lookback=5)
        assert drift.span_count == 1

    def test_drift_analysis_with_data(self):
        self.mgr.snapshot(self._make_report("R1", pass_rate=0.85, hallu=0.15, cit=0.72, ece=0.06), version="1.0.0")
        self.mgr.snapshot(self._make_report("R2", pass_rate=0.90, hallu=0.10, cit=0.80, ece=0.04), version="1.0.1")
        drift = self.mgr.drift_analysis(lookback=5)
        assert drift.span_count == 2
        assert len(drift.metrics) == 4

    def test_compare_two_snapshots(self):
        meta1 = self.mgr.snapshot(self._make_report("R1", pass_rate=0.85, hallu=0.15, cit=0.72, ece=0.06), version="1.0.0")
        meta2 = self.mgr.snapshot(self._make_report("R2", pass_rate=0.90, hallu=0.10, cit=0.80, ece=0.04), version="1.0.1")
        drift = self.mgr.compare(meta1.snapshot_id, meta2.snapshot_id)
        assert drift.span_count == 2

    def test_list_snapshots_respects_limit(self):
        for i in range(5):
            self.mgr.snapshot(
                self._make_report(f"R{i}"), version=f"1.0.{i}"
            )
        snaps = self.mgr.list_snapshots(limit=3)
        assert len(snaps) == 3

    def test_load_index(self):
        self.mgr.snapshot(self._make_report(), version="1.0.0")
        index = self.mgr.load_index()
        assert len(index.snapshots) == 1
        assert isinstance(index, BaselineIndex)

    def test_promotion_blocked_by_regression(self):
        """Promotion should be blocked when drift shows degradation."""
        meta1 = self.mgr.snapshot(
            self._make_report("R1", pass_rate=0.90, hallu=0.10, cit=0.80, ece=0.04),
            version="1.0.0",
        )
        self.mgr.promote(meta1.snapshot_id, force=True)

        meta2 = self.mgr.snapshot(
            self._make_report("R2", pass_rate=0.70, hallu=0.30, cit=0.55, ece=0.15),
            version="1.0.1",
        )
        result = self.mgr.promote(meta2.snapshot_id)
        assert result.gates_passed is False
        assert "blocked" in result.message.lower()


# ── Drift Analysis ────────────────────────────────────────────────

class TestDriftAnalysis:
    def test_linear_regression_positive_slope(self):
        slope = _linear_regression_slope([0.8, 0.85, 0.90, 0.95])
        assert slope > 0

    def test_linear_regression_negative_slope(self):
        slope = _linear_regression_slope([0.95, 0.90, 0.85, 0.80])
        assert slope < 0

    def test_linear_regression_flat(self):
        slope = _linear_regression_slope([0.9, 0.9, 0.9, 0.9])
        assert abs(slope) < 0.0001

    def test_linear_regression_single_point(self):
        slope = _linear_regression_slope([0.9])
        assert slope == 0.0

    def test_compute_drift_metric(self):
        metric = _compute_drift_metric(
            "pass_rate", [0.8, 0.85, 0.90], ["a", "b", "c"]
        )
        assert metric.metric_name == "pass_rate"
        assert len(metric.values) == 3
        assert metric.slope > 0

    def test_trend_improving_pass_rate(self):
        metric = DriftMetric(
            metric_name="pass_rate", values=[0.8, 0.85, 0.90],
            labels=["a", "b", "c"], slope=0.05,
        )
        assert _classify_trend(metric) == TrendDirection.IMPROVING

    def test_trend_improving_hallucination(self):
        """Lower hallucination is better — negative slope is improving."""
        metric = DriftMetric(
            metric_name="aggregate_hallucination_score", values=[0.20, 0.15, 0.10],
            labels=["a", "b", "c"], slope=-0.05,
        )
        assert _classify_trend(metric) == TrendDirection.IMPROVING

    def test_trend_degrading_hallucination(self):
        """Higher hallucination is worse — positive slope is degrading."""
        metric = DriftMetric(
            metric_name="aggregate_hallucination_score", values=[0.10, 0.15, 0.20],
            labels=["a", "b", "c"], slope=0.05,
        )
        assert _classify_trend(metric) == TrendDirection.DEGRADING

    def test_trend_stable(self):
        metric = DriftMetric(
            metric_name="pass_rate", values=[0.9, 0.901, 0.9],
            labels=["a", "b", "c"], slope=0.0,
        )
        assert _classify_trend(metric) == TrendDirection.STABLE

    def test_compute_drift_full_report(self):
        meta1 = BaselineMetadata(snapshot_id="a", version="1.0.0")
        meta2 = BaselineMetadata(snapshot_id="b", version="1.0.1")
        snap1 = BaselineSnapshot(
            metadata=meta1, pass_rate=0.85,
            aggregate_hallucination_score=0.15, aggregate_citation_score=0.72,
            calibration_ece=0.06, calibration_mce=0.12,
        )
        snap2 = BaselineSnapshot(
            metadata=meta2, pass_rate=0.90,
            aggregate_hallucination_score=0.10, aggregate_citation_score=0.80,
            calibration_ece=0.04, calibration_mce=0.10,
        )
        drift = compute_drift([snap1, snap2])
        assert drift.span_count == 2
        assert len(drift.metrics) == 4
        assert drift.baseline_range[0] == "a"
        assert drift.baseline_range[1] == "b"
