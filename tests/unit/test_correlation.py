"""tests/unit/test_correlation.py — tests for autonomous alert correlation"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime, timedelta

import pytest

from operations.correlation.schemas import (
    AlertCluster,
    AlertRecord,
    CorrelationReport,
    CrossServiceDependency,
    FingerprintResult,
    RootCauseRanking,
    TemporalCorrelation,
)
from operations.correlation.fingerprint import AlertFingerprinter
from operations.correlation.aggregator import AlertAggregator
from operations.correlation.temporal import TemporalCorrelator
from operations.correlation.root_cause import RootCauseRanker
from operations.correlation.clustering import IncidentClusterer
from operations.correlation.cross_service import CrossServiceCorrelator
from operations.correlation.reporter import CorrelationReporter


def _make_alert(**kwargs):
    defaults = {
        "alert_id": "ALERT-001",
        "source": "prometheus",
        "service": "api",
        "message": "High error rate detected",
        "timestamp": datetime.utcnow(),
        "severity": "high",
        "tags": ["api", "error"],
    }
    defaults.update(kwargs)
    return AlertRecord(**defaults)


class TestAlertSchemas:
    def test_alert_record_defaults(self):
        alert = AlertRecord(
            alert_id="A1", source="test", service="api", message="test", timestamp=datetime.utcnow()
        )
        assert alert.severity == "medium"
        assert alert.tags == []

    def test_correlation_report_version(self):
        report = CorrelationReport(report_id="CORR-001")
        assert report.__version__ == "1.0.0"

    def test_fingerprint_result_defaults(self):
        result = FingerprintResult(fingerprint="abc", input_alert_id="A1")
        assert not result.is_duplicate
        assert result.similar_alert_ids == []


class TestAlertFingerprinter:
    def test_deterministic(self):
        fp = AlertFingerprinter()
        a1 = _make_alert(alert_id="A1", message="Error in api")
        a2 = _make_alert(alert_id="A2", message="Error in api")
        assert fp.fingerprint(a1) == fp.fingerprint(a2)

    def test_different_content(self):
        fp = AlertFingerprinter()
        a1 = _make_alert(alert_id="A1", message="Error in api")
        a2 = _make_alert(alert_id="A2", message="Timeout in worker")
        assert fp.fingerprint(a1) != fp.fingerprint(a2)

    def test_find_duplicates_match(self):
        fp = AlertFingerprinter()
        alert = _make_alert(alert_id="A1", message="Error in api")
        existing = {fp.fingerprint(alert): ["PREV-001"]}
        result = fp.find_duplicates(alert, existing)
        assert result.is_duplicate
        assert "PREV-001" in result.similar_alert_ids

    def test_find_duplicates_no_match(self):
        fp = AlertFingerprinter()
        alert = _make_alert(alert_id="A1", message="Error in api")
        result = fp.find_duplicates(alert, {})
        assert not result.is_duplicate


class TestAlertAggregator:
    def test_empty(self):
        agg = AlertAggregator()
        assert agg.aggregate([]) == []

    def test_single_alert(self):
        agg = AlertAggregator()
        alert = _make_alert()
        clusters = agg.aggregate([alert])
        assert len(clusters) == 1
        assert clusters[0].count == 1

    def test_duplicates_merged(self):
        agg = AlertAggregator()
        a1 = _make_alert(alert_id="A1", message="Same error")
        a2 = _make_alert(alert_id="A2", message="Same error")
        clusters = agg.aggregate([a1, a2])
        assert len(clusters) == 1
        assert clusters[0].count == 2

    def test_different_separated(self):
        agg = AlertAggregator()
        a1 = _make_alert(alert_id="A1", message="Error A", source="s1")
        a2 = _make_alert(alert_id="A2", message="Error B", source="s2")
        clusters = agg.aggregate([a1, a2])
        assert len(clusters) == 2


class TestTemporalCorrelator:
    def test_empty(self):
        tc = TemporalCorrelator()
        assert tc.correlate([]) == []

    def test_single_alert(self):
        tc = TemporalCorrelator()
        assert tc.correlate([_make_alert()]) == []

    def test_co_occurring(self):
        tc = TemporalCorrelator()
        now = datetime.utcnow()
        alerts = [
            _make_alert(alert_id="A1", timestamp=now),
            _make_alert(alert_id="A2", timestamp=now + timedelta(minutes=5)),
            _make_alert(alert_id="A3", timestamp=now + timedelta(minutes=10)),
        ]
        correlations = tc.correlate(alerts, window_minutes=15)
        assert len(correlations) >= 1
        assert correlations[0].co_occurrence_count >= 2

    def test_no_co_occurrence(self):
        tc = TemporalCorrelator()
        now = datetime.utcnow()
        alerts = [
            _make_alert(alert_id="A1", timestamp=now),
            _make_alert(alert_id="A2", timestamp=now + timedelta(hours=2)),
        ]
        correlations = tc.correlate(alerts, window_minutes=15)
        assert len(correlations) == 0


class TestRootCauseRanker:
    def test_empty(self):
        ranker = RootCauseRanker()
        assert ranker.rank([]) == []

    def test_ranking_without_graph(self):
        ranker = RootCauseRanker()
        alert = _make_alert(service="api")
        cluster = AlertCluster(cluster_id="C1", root_alert=alert)
        rankings = ranker.rank([cluster])
        assert len(rankings) == 1
        assert rankings[0].candidate_service == "api"
        assert rankings[0].rank == 1

    def test_ranking_with_dependency_graph(self):
        ranker = RootCauseRanker()
        graph = {
            "db": CrossServiceDependency(service_name="db", depends_on=[], depended_on_by=["api", "worker"]),
            "api": CrossServiceDependency(service_name="api", depends_on=["db"], depended_on_by=[]),
            "worker": CrossServiceDependency(service_name="worker", depends_on=["db"], depended_on_by=[]),
        }
        alert_db = _make_alert(alert_id="A1", service="db")
        alert_api = _make_alert(alert_id="A2", service="api")
        clusters = [
            AlertCluster(cluster_id="C1", root_alert=alert_db, count=3),
            AlertCluster(cluster_id="C2", root_alert=alert_api, count=1),
        ]
        rankings = ranker.rank(clusters, graph)
        assert len(rankings) == 2
        # db should rank higher than api since it has more dependents
        assert rankings[0].candidate_service == "db"


class TestIncidentClusterer:
    def test_empty(self):
        ic = IncidentClusterer()
        assert ic.cluster_by_similarity([]) == []

    def test_similar_tags_merged(self):
        ic = IncidentClusterer()
        a1 = _make_alert(alert_id="A1", tags=["api", "timeout"])
        a2 = _make_alert(alert_id="A2", tags=["api", "timeout", "db"])
        clusters = ic.cluster_by_similarity([a1, a2], threshold=0.5)
        assert len(clusters) == 1
        assert clusters[0].count == 2

    def test_dissimilar_tags_separated(self):
        ic = IncidentClusterer()
        a1 = _make_alert(alert_id="A1", tags=["api"])
        a2 = _make_alert(alert_id="A2", tags=["worker", "queue"])
        clusters = ic.cluster_by_similarity([a1, a2], threshold=0.5)
        assert len(clusters) == 2


class TestCrossServiceCorrelator:
    def test_build_dependency_graph(self):
        service_map = {"api": ["db", "redis"], "worker": ["db", "queue"]}
        graph = CrossServiceCorrelator.build_dependency_graph(service_map)
        assert "db" in graph
        assert "api" in graph["db"].depended_on_by
        assert "worker" in graph["db"].depended_on_by

    def test_find_cascading_failures(self):
        cs = CrossServiceCorrelator()
        graph = {
            "api": CrossServiceDependency(service_name="api", depends_on=["db"], depended_on_by=[]),
            "db": CrossServiceDependency(service_name="db", depends_on=[], depended_on_by=["api"]),
        }
        now = datetime.utcnow()
        alerts = [
            _make_alert(alert_id="A1", service="db", timestamp=now),
            _make_alert(alert_id="A2", service="api", timestamp=now + timedelta(minutes=5)),
        ]
        cascades = cs.find_cascading_failures(alerts, graph)
        assert len(cascades) >= 1
        assert "db" in cascades[0]
        assert "api" in cascades[0]

    def test_no_cascading_without_dependency(self):
        cs = CrossServiceCorrelator()
        now = datetime.utcnow()
        alerts = [
            _make_alert(alert_id="A1", service="api", timestamp=now),
            _make_alert(alert_id="A2", service="worker", timestamp=now + timedelta(minutes=5)),
        ]
        cascades = cs.find_cascading_failures(alerts, {})
        assert len(cascades) == 0


class TestCorrelationReporter:
    def setup_method(self):
        self.tmpdir = tempfile.mkdtemp(prefix="corr_reporter_test_")

    def teardown_method(self):
        import shutil
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_export_json(self):
        reporter = CorrelationReporter(output_dir=self.tmpdir)
        report = CorrelationReport(report_id="CORR-TEST-001", summary="Test correlation")
        path = reporter.export_json(report)
        assert os.path.exists(path)
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        assert data["report_id"] == "CORR-TEST-001"

    def test_export_markdown(self):
        reporter = CorrelationReporter(output_dir=self.tmpdir)
        report = CorrelationReport(
            report_id="CORR-TEST-002",
            summary="Test report",
            total_alerts=10,
            deduplicated_alerts=3,
            root_cause_rankings=[
                RootCauseRanking(candidate_service="db", score=10.0, rank=1),
            ],
        )
        path = reporter.export_markdown(report)
        assert os.path.exists(path)
        with open(path, encoding="utf-8") as f:
            content = f.read()
        assert "CORR-TEST-002" in content
        assert "db" in content
