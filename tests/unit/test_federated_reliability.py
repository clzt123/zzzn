"""tests/unit/test_federated_reliability.py — unit tests for federated reliability intelligence"""

from __future__ import annotations

import json
import os
import tempfile
from datetime import datetime

import pytest

from reliability.federated.schemas import (
    CascadingFailurePrediction,
    CrossRegionReliabilityScore,
    FactoryClusterHealth,
    FederatedReliabilityReport,
    FederationHealthIndex,
    GlobalAnomalyPropagationDetection,
    GlobalReliabilityScore,
    PropagationRisk,
    RegionRiskMatrix,
)
from reliability.federated.global_score import GlobalReliabilityScorer
from reliability.federated.risk_matrix import RegionRiskMatrixBuilder
from reliability.federated.propagation import PropagationRiskAnalyzer
from reliability.federated.federation_health import FederationHealthIndexer
from reliability.federated.cluster_health import FactoryClusterHealthAnalyzer
from reliability.federated.cascading import CascadingFailurePredictor
from reliability.federated.anomaly_propagation import GlobalAnomalyPropagationDetector
from reliability.federated.engine import FederatedReliabilityEngine
from reliability.federated.reporter import FederatedReliabilityReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestSchemas:
    """Tests for Pydantic schema models."""

    def test_defaults_and_version(self):
        """Verify default values and __version__ field on a representative schema."""
        gs = GlobalReliabilityScore(score=85.0)
        assert gs.__version__ == "1.0.0"
        assert gs.trend == "stable"
        assert gs.regions_assessed == 0
        assert gs.composite_weight == 0.5
        assert gs.score == 85.0
        assert gs.score_id.startswith("GRS-")

    def test_score_constraints_are_enforced(self):
        """Ge/le constraints should raise validation errors for out-of-range values."""
        with pytest.raises(Exception):
            GlobalReliabilityScore(score=150.0)

        with pytest.raises(Exception):
            GlobalReliabilityScore(score=-5.0)


# ---------------------------------------------------------------------------
# GlobalReliabilityScorer
# ---------------------------------------------------------------------------

class TestGlobalScore:
    """Tests for GlobalReliabilityScorer."""

    def test_compute_weighted_average(self):
        scorer = GlobalReliabilityScorer()
        region_scores = {"us-east": 90.0, "eu-west": 80.0, "ap-south": 70.0}
        result = scorer.compute(region_scores)

        expected = (90 + 80 + 70) / 3  # equal weights by default
        assert result.score == pytest.approx(expected, 0.01)
        assert result.regions_assessed == 3

    def test_trend_direction(self):
        assert GlobalReliabilityScorer.trend(85.0, 80.0) == "improving"
        assert GlobalReliabilityScorer.trend(75.0, 80.0) == "declining"
        assert GlobalReliabilityScorer.trend(80.0, 80.0) == "stable"


# ---------------------------------------------------------------------------
# RegionRiskMatrixBuilder
# ---------------------------------------------------------------------------

class TestRiskMatrix:
    """Tests for RegionRiskMatrixBuilder."""

    def test_build_high_risk(self):
        builder = RegionRiskMatrixBuilder()
        dims = {"latency": 0.9, "errors": 0.8, "cost": 0.75}
        matrix = builder.build("us-east", dims)

        average = (0.9 + 0.8 + 0.75) / 3
        assert matrix.overall_risk_score == pytest.approx(average, 0.001)
        assert matrix.risk_level == "critical"
        assert matrix.region_id == "us-east"

    def test_compare_returns_highest(self):
        builder = RegionRiskMatrixBuilder()
        m1 = builder.build("a", {"x": 0.2})
        m2 = builder.build("b", {"x": 0.9})
        m3 = builder.build("c", {"x": 0.5})

        result = builder.compare([m1, m2, m3])
        assert result["highest_risk_region"] == "b"
        assert result["highest_risk_score"] == pytest.approx(0.9, 0.01)
        assert result["region_count"] == 3


# ---------------------------------------------------------------------------
# PropagationRiskAnalyzer
# ---------------------------------------------------------------------------

class TestPropagation:
    """Tests for PropagationRiskAnalyzer."""

    def test_analyze_bfs_traversal(self):
        analyzer = PropagationRiskAnalyzer()
        graph = {
            "A": ["B", "C"],
            "B": ["D"],
            "C": ["D", "E"],
        }
        result = analyzer.analyze("A", graph, failure_prob=0.8)

        assert result.source_region == "A"
        assert set(result.at_risk_regions) == {"B", "C", "D", "E"}
        assert result.propagation_probability == 0.8
        assert result.estimated_impact_scope == 4


# ---------------------------------------------------------------------------
# FederationHealthIndexer
# ---------------------------------------------------------------------------

class TestFederationHealth:
    """Tests for FederationHealthIndexer."""

    def test_compute_healthy_federation(self):
        indexer = FederationHealthIndexer()
        region_scores = {"us": 95.0, "eu": 88.0, "ap": 92.0}
        result = indexer.compute(region_scores)

        expected = (95 + 88 + 92) / 3
        assert result.overall_health_score == pytest.approx(expected, 0.01)
        assert result.degradation_count == 0
        assert result.healthy is True


# ---------------------------------------------------------------------------
# FactoryClusterHealthAnalyzer
# ---------------------------------------------------------------------------

class TestClusterHealth:
    """Tests for FactoryClusterHealthAnalyzer."""

    def test_analyze_cluster(self):
        analyzer = FactoryClusterHealthAnalyzer()
        factory_ids = ["f1", "f2", "f3"]
        scores = {"f1": 95.0, "f2": 70.0, "f3": 85.0}
        result = analyzer.analyze(factory_ids, scores)

        expected_avg = (95 + 70 + 85) / 3
        assert result.cluster_score == pytest.approx(expected_avg, 0.01)
        assert result.best_performer == "f1"
        assert result.worst_performer == "f2"
        assert result.status == "healthy"


# ---------------------------------------------------------------------------
# CascadingFailurePredictor
# ---------------------------------------------------------------------------

class TestCascading:
    """Tests for CascadingFailurePredictor."""

    def test_predict_cascade_path(self):
        predictor = CascadingFailurePredictor()
        graph = {
            "R1": ["R2"],
            "R2": ["R3", "R4"],
            "R3": ["R5"],
        }
        result = predictor.predict("R1", graph, failure_prob=0.7)

        assert result.trigger_region == "R1"
        assert len(result.predicted_cascade_path) >= 3
        assert result.predicted_cascade_path[0] == "R1"
        assert result.cascade_probability > 0
        assert len(result.mitigation_actions) > 0


# ---------------------------------------------------------------------------
# GlobalAnomalyPropagationDetector
# ---------------------------------------------------------------------------

class TestAnomalyPropagation:
    """Tests for GlobalAnomalyPropagationDetector."""

    def test_detect_propagation(self):
        detector = GlobalAnomalyPropagationDetector()
        region_anomalies = {
            "us-east": 0.9,
            "eu-west": 0.8,
            "ap-south": 0.3,
        }
        result = detector.detect(
            anomaly_signature="latency_spike_v2",
            source_region="us-east",
            region_anomalies=region_anomalies,
            threshold=0.6,
        )

        assert result is not None
        assert result.source_region == "us-east"
        assert "eu-west" in result.propagated_to_regions
        assert "ap-south" not in result.propagated_to_regions
        assert result.anomaly_type == "latency"


# ---------------------------------------------------------------------------
# FederatedReliabilityEngine
# ---------------------------------------------------------------------------

class TestEngine:
    """Tests for the singleton FederatedReliabilityEngine."""

    def test_singleton_returns_same_instance(self):
        FederatedReliabilityEngine.reset_instance()
        e1 = FederatedReliabilityEngine.get_instance()
        e2 = FederatedReliabilityEngine.get_instance()
        assert e1 is e2
        FederatedReliabilityEngine.reset_instance()

    def test_assess_with_data(self):
        FederatedReliabilityEngine.reset_instance()
        engine = FederatedReliabilityEngine.get_instance()

        data = {
            "region_scores": {"us-east": 90.0, "eu-west": 85.0, "ap-south": 70.0},
            "risk_matrices": [
                {"region_id": "us-east", "risk_dimensions": {"latency": 0.2, "errors": 0.1}},
                {"region_id": "eu-west", "risk_dimensions": {"latency": 0.8, "errors": 0.7}},
            ],
            "propagation_graphs": [
                {
                    "source_region": "us-east",
                    "dependency_graph": {"us-east": ["eu-west"], "eu-west": ["ap-south"]},
                    "failure_prob": 0.3,
                }
            ],
            "factory_clusters": [
                {
                    "factory_ids": ["f1", "f2"],
                    "scores": {"f1": 95.0, "f2": 88.0},
                }
            ],
            "cascading_triggers": [
                {
                    "trigger_region": "us-east",
                    "dependency_graph": {"us-east": ["eu-west"], "eu-west": ["ap-south"]},
                    "failure_prob": 0.5,
                }
            ],
            "region_anomalies": [
                {
                    "anomaly_signature": "latency_spike",
                    "source_region": "us-east",
                    "region_anomalies": {"us-east": 0.9, "eu-west": 0.7, "ap-south": 0.3},
                    "threshold": 0.6,
                }
            ],
        }

        report = engine.assess(data)
        assert isinstance(report, FederatedReliabilityReport)
        assert len(report.global_scores) == 1
        assert len(report.risk_matrices) == 2
        assert len(report.propagation_risks) == 1
        assert len(report.cluster_healths) == 1
        assert len(report.cascading_predictions) == 1
        assert len(report.anomaly_detections) == 1
        assert report.overall_status in ("healthy", "degraded", "critical", "unknown")
        assert report.summary != ""

        FederatedReliabilityEngine.reset_instance()


# ---------------------------------------------------------------------------
# FederatedReliabilityReporter
# ---------------------------------------------------------------------------

class TestReporter:
    """Tests for FederatedReliabilityReporter."""

    def test_export_json(self):
        engine = FederatedReliabilityEngine.get_instance()
        FederatedReliabilityEngine.reset_instance()
        engine = FederatedReliabilityEngine.get_instance()

        report = engine.assess({
            "region_scores": {"us-east": 90.0, "eu-west": 85.0},
        })

        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = FederatedReliabilityReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.isfile(path)
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == report.report_id
            assert "global_scores" in data

        FederatedReliabilityEngine.reset_instance()

    def test_export_markdown(self):
        engine = FederatedReliabilityEngine.get_instance()
        FederatedReliabilityEngine.reset_instance()
        engine = FederatedReliabilityEngine.get_instance()

        report = engine.assess({
            "region_scores": {"us-east": 90.0, "eu-west": 85.0},
            "risk_matrices": [
                {"region_id": "us-east", "risk_dimensions": {"latency": 0.3}},
            ],
            "factory_clusters": [
                {
                    "factory_ids": ["f1", "f2"],
                    "scores": {"f1": 95.0, "f2": 88.0},
                }
            ],
            "cascading_triggers": [
                {
                    "trigger_region": "us-east",
                    "dependency_graph": {"us-east": ["eu-west"]},
                    "failure_prob": 0.4,
                }
            ],
            "region_anomalies": [
                {
                    "anomaly_signature": "latency_spike",
                    "source_region": "us-east",
                    "region_anomalies": {"us-east": 0.9, "eu-west": 0.7},
                    "threshold": 0.6,
                }
            ],
        })

        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = FederatedReliabilityReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.isfile(path)
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "Federated Reliability Report" in content
            assert report.report_id in content
            assert "Global Reliability Scores" in content
            assert "Region Risk Matrices" in content
            assert "Propagation Risks" in content
            assert "Factory Cluster Health" in content
            assert "Cascading Failure Predictions" in content
            assert "Global Anomaly Propagation Detections" in content

        FederatedReliabilityEngine.reset_instance()
