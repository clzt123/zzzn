"""tests/unit/test_knowledge_federation.py — tests for federated knowledge layer"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from federation.knowledge.schemas import (
    FederatedInsight,
    ConfidenceDistribution,
    LineageGraph,
    RegionalPatternMap,
    CrossFactoryPattern,
    FederatedRCACorrelation,
    SharedDefectIntelligence,
    RegionalEmbeddingFederation,
    PolicyFilteredExchange,
    TenantSafeAggregation,
    SemanticConflictResolution,
    KnowledgeFederationReport,
)
from federation.knowledge.pattern_learner import CrossFactoryPatternLearner
from federation.knowledge.rca_correlation import FederatedRCACorrelator
from federation.knowledge.defect_intelligence import SharedDefectIntelManager
from federation.knowledge.embedding_federation import RegionalEmbeddingFederator
from federation.knowledge.policy_filter import PolicyFilteredExchangeManager
from federation.knowledge.tenant_aggregation import TenantSafeAggregator
from federation.knowledge.conflict_resolver import SemanticConflictResolver
from federation.knowledge.lineage import KnowledgeLineageTracker
from federation.knowledge.engine import KnowledgeFederationEngine
from federation.knowledge.reporter import KnowledgeFederationReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestKnowledgeFederationSchemas:
    def test_insight_defaults(self):
        ins = FederatedInsight(insight_id="I1")
        assert ins.insight_type == "pattern"
        assert ins.confidence == 0.0
        assert ins.tenant_ids == []

    def test_confidence_distribution(self):
        cd = ConfidenceDistribution(distribution_id="CD1", insight_type="pattern")
        assert cd.sample_count == 0

    def test_lineage_immutable(self):
        lg = LineageGraph(lineage_id="L1", source_insight_id="S1")
        assert lg.immutable is True

    def test_cross_factory_pattern(self):
        cfp = CrossFactoryPattern(pattern_id="P1", pattern_name="test")
        assert cfp.severity == "low"

    def test_rca_correlation_defaults(self):
        rca = FederatedRCACorrelation(correlation_id="C1", primary_rca_id="R1")
        assert rca.cross_region is False

    def test_shared_defect_intelligence(self):
        sdi = SharedDefectIntelligence(defect_id="D1", defect_signature="sig", source_region="us")
        assert sdi.shareable is True

    def test_embedding_federation_defaults(self):
        emb = RegionalEmbeddingFederation(federation_id="F1")
        assert emb.aggregation_method == "federated_averaging"

    def test_policy_filtered_exchange(self):
        ex = PolicyFilteredExchange(exchange_id="E1", source_region="us", target_region="eu")
        assert ex.allowed is True

    def test_tenant_safe_aggregation(self):
        agg = TenantSafeAggregation(aggregation_id="A1", metric_name="test")
        assert agg.safe_to_publish is True

    def test_semantic_conflict(self):
        scr = SemanticConflictResolution(
            resolution_id="R1",
            conflict_type="concept",
            region_a="us",
            region_b="eu",
            conflicting_entity="threshold",
        )
        assert scr.resolution_strategy == "confidence_weighted"

    def test_report_version(self):
        report = KnowledgeFederationReport(report_id="KF-001")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# Pattern Learner
# ---------------------------------------------------------------------------

class TestCrossFactoryPatternLearner:
    def test_learn_insufficient_factories(self):
        learner = CrossFactoryPatternLearner()
        insights = [
            FederatedInsight(insight_id="I1", source_region="us", source_factory="f1", confidence=0.8),
        ]
        patterns = learner.learn(insights, min_factories=2)
        assert len(patterns) == 0

    def test_learn_cross_factory_pattern(self):
        learner = CrossFactoryPatternLearner()
        insights = [
            FederatedInsight(insight_id="I1", source_region="us", source_factory="f1", insight_type="defect", confidence=0.85),
            FederatedInsight(insight_id="I2", source_region="eu", source_factory="f2", insight_type="defect", confidence=0.82),
        ]
        patterns = learner.learn(insights)
        assert len(patterns) >= 1
        assert patterns[0].correlation_score > 0

    def test_extract_regional_map(self):
        learner = CrossFactoryPatternLearner()
        patterns = [
            CrossFactoryPattern(
                pattern_id="P1", pattern_name="p1",
                affected_factories=["f1", "f2"],
                affected_regions=["us", "eu"],
            ),
        ]
        rmap = learner.extract_regional_map(patterns)
        assert "us" in rmap
        assert "eu" in rmap


# ---------------------------------------------------------------------------
# RCA Correlation
# ---------------------------------------------------------------------------

class TestFederatedRCACorrelator:
    def test_no_correlation(self):
        corr = FederatedRCACorrelator()
        records = [
            {"id": "r1", "keywords": ["cpu"], "region": "us", "factory": "f1", "root_cause": "cpu"},
            {"id": "r2", "keywords": ["memory"], "region": "eu", "factory": "f2", "root_cause": "memory"},
        ]
        result = corr.correlate(records, min_similarity=0.6)
        assert len(result) == 0

    def test_cross_region_correlation(self):
        corr = FederatedRCACorrelator()
        records = [
            {"id": "r1", "keywords": ["pool", "exhaustion", "connection"], "region": "us", "factory": "f1", "root_cause": "connection pool"},
            {"id": "r2", "keywords": ["pool", "exhaustion", "timeout"], "region": "eu", "factory": "f2", "root_cause": "connection pool"},
        ]
        result = corr.correlate(records, min_similarity=0.5)
        assert len(result) == 1
        assert result[0].cross_region is True
        assert result[0].correlation_strength > 0


# ---------------------------------------------------------------------------
# Defect Intelligence
# ---------------------------------------------------------------------------

class TestSharedDefectIntel:
    def test_share_defect(self):
        di = SharedDefectIntelManager()
        defect = di.share("null-pointer-config", "us", category="config", description="Config missing", mitigation="Add fallback", tenant_ids=["t1"])
        assert defect.anonymized_description != ""
        assert defect.affected_tenant_count == 1

    def test_find_similar(self):
        di = SharedDefectIntelManager()
        di.share("null pointer config missing", "us")
        di.share("memory leak startup", "eu")
        results = di.find_similar("null pointer config error", min_similarity=0.3)
        assert len(results) >= 1

    def test_total_shared(self):
        di = SharedDefectIntelManager()
        di.share("sig-a", "us")
        di.share("sig-b", "eu")
        assert di.total_shared() == 2


# ---------------------------------------------------------------------------
# Embedding Federation
# ---------------------------------------------------------------------------

class TestRegionalEmbeddingFederator:
    def test_federated_averaging(self):
        fed = RegionalEmbeddingFederator()
        embeddings = {
            "us": [0.1, 0.2, 0.3],
            "eu": [0.3, 0.4, 0.5],
        }
        result = fed.federate(embeddings, method="federated_averaging")
        assert len(result.aggregated_embedding) == 3
        assert result.participant_regions == 2

    def test_weighted_average(self):
        fed = RegionalEmbeddingFederator()
        embeddings = {"us": [0.0, 1.0], "eu": [1.0, 0.0]}
        weights = {"us": 3.0, "eu": 1.0}
        result = fed.federate(embeddings, method="weighted_average", weights=weights)
        assert result.aggregated_embedding[0] < 0.5

    def test_empty_embeddings(self):
        fed = RegionalEmbeddingFederator()
        result = fed.federate({})
        assert result.participant_regions == 0
        assert result.aggregated_embedding == []

    def test_divergence_nonzero(self):
        fed = RegionalEmbeddingFederator()
        embeddings = {
            "us": [0.0, 0.0],
            "eu": [1.0, 1.0],
        }
        result = fed.federate(embeddings)
        assert result.divergence_score > 0


# ---------------------------------------------------------------------------
# Policy Filter
# ---------------------------------------------------------------------------

class TestPolicyFilteredExchange:
    def test_exchange_no_policies(self):
        pf = PolicyFilteredExchangeManager()
        insights = [FederatedInsight(insight_id="I1", source_region="us")]
        result = pf.exchange("us", "eu", insights)
        assert result.allowed is True
        assert len(result.insight_ids) == 1

    def test_exchange_blocked_by_policy(self):
        pf = PolicyFilteredExchangeManager()
        pf.add_policy("eu-data-residency", {"regions": ["eu"], "blocked_regions": ["us"]})
        insights = [FederatedInsight(insight_id="I1", source_region="eu")]
        result = pf.exchange("eu", "us", insights)
        assert not result.allowed

    def test_exchange_confidence_threshold(self):
        pf = PolicyFilteredExchangeManager()
        pf.add_policy("high-confidence-only", {"min_confidence": 0.9})
        insights = [
            FederatedInsight(insight_id="I1", source_region="us", confidence=0.95),
            FederatedInsight(insight_id="I2", source_region="us", confidence=0.5),
        ]
        result = pf.exchange("us", "eu", insights)
        assert len(result.insight_ids) == 1


# ---------------------------------------------------------------------------
# Tenant Aggregation
# ---------------------------------------------------------------------------

class TestTenantSafeAggregator:
    def test_below_threshold(self):
        agg = TenantSafeAggregator(min_tenant_threshold=3)
        agg.add_metric("t1", "throughput", 100.0)
        agg.add_metric("t2", "throughput", 200.0)
        result = agg.aggregate("throughput")
        assert not result.safe_to_publish

    def test_safe_publish(self):
        agg = TenantSafeAggregator(min_tenant_threshold=2)
        agg.add_metric("t1", "throughput", 100.0)
        agg.add_metric("t2", "throughput", 200.0)
        agg.add_metric("t3", "throughput", 300.0)
        result = agg.aggregate("throughput")
        assert result.safe_to_publish
        assert result.tenant_count == 3

    def test_aggregate_all(self):
        agg = TenantSafeAggregator(min_tenant_threshold=1)
        agg.add_metric("t1", "latency", 50.0)
        agg.add_metric("t1", "throughput", 100.0)
        results = agg.aggregate_all()
        assert len(results) == 2


# ---------------------------------------------------------------------------
# Conflict Resolver
# ---------------------------------------------------------------------------

class TestSemanticConflictResolver:
    def test_confidence_weighted_strategy(self):
        resolver = SemanticConflictResolver()
        result = resolver.resolve(
            "us", "eu", "threshold_alert",
            region_a_value="95", region_b_value="90",
            confidence_a=0.9, confidence_b=0.5,
            strategy="confidence_weighted",
        )
        assert result.resolved_value == "95"
        assert result.resolution_confidence > 0.5

    def test_region_priority_strategy(self):
        resolver = SemanticConflictResolver()
        result = resolver.resolve(
            "us", "eu", "threshold_alert",
            region_a_value="95", region_b_value="90",
            strategy="region_priority",
            region_priorities={"us": 10, "eu": 5},
        )
        assert result.resolved_value == "95"

    def test_resolve_batch(self):
        resolver = SemanticConflictResolver()
        conflicts = [
            {"region_a": "us", "region_b": "eu", "entity": "threshold", "type": "threshold", "value_a": "95", "value_b": "90", "confidence_a": 0.9, "confidence_b": 0.7},
            {"region_a": "us", "region_b": "ap", "entity": "alert_window", "type": "threshold", "value_a": "300", "value_b": "600", "confidence_a": 0.6, "confidence_b": 0.8},
        ]
        results = resolver.resolve_batch(conflicts)
        assert len(results) == 2


# ---------------------------------------------------------------------------
# Lineage
# ---------------------------------------------------------------------------

class TestKnowledgeLineageTracker:
    def test_record_lineage(self):
        tracker = KnowledgeLineageTracker()
        entry = tracker.record("ins-1", "content v1", transformation="ingest")
        assert entry.immutable is True
        assert entry.source_insight_id == "ins-1"

    def test_derive_and_verify(self):
        tracker = KnowledgeLineageTracker()
        entry = tracker.record("ins-1", "original content")
        derived = tracker.derive(entry.lineage_id, "transformed content", transformation="transform")
        assert derived is not None
        assert derived.parent_lineage_id == entry.lineage_id
        assert tracker.verify(derived.lineage_id, "transformed content")
        assert not tracker.verify(derived.lineage_id, "wrong content")

    def test_get_ancestry(self):
        tracker = KnowledgeLineageTracker()
        e1 = tracker.record("ins-1", "v1")
        e2 = tracker.derive(e1.lineage_id, "v2")
        ancestry = tracker.get_ancestry(e2.lineage_id)
        assert len(ancestry) == 2


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestKnowledgeFederationEngine:
    def test_singleton(self):
        e1 = KnowledgeFederationEngine.get_instance()
        e2 = KnowledgeFederationEngine.get_instance()
        assert e1 is e2
        KnowledgeFederationEngine.reset_instance()

    def test_federate_empty(self):
        engine = KnowledgeFederationEngine()
        report = engine.federate()
        assert isinstance(report, KnowledgeFederationReport)
        assert report.overall_health == "unknown"
        KnowledgeFederationEngine.reset_instance()

    def test_federate_with_data(self):
        engine = KnowledgeFederationEngine()
        report = engine.federate(data={
            "insights": [
                {"id": "I1", "region": "us", "factory": "f1", "type": "defect", "confidence": 0.85},
                {"id": "I2", "region": "eu", "factory": "f2", "type": "defect", "confidence": 0.82},
            ],
            "rca_records": [
                {"id": "r1", "keywords": ["pool", "exhaustion"], "region": "us", "factory": "f1", "root_cause": "pool"},
                {"id": "r2", "keywords": ["pool", "timeout"], "region": "eu", "factory": "f2", "root_cause": "pool"},
            ],
        })
        assert len(report.patterns) >= 1
        assert report.confidence_distribution is not None
        KnowledgeFederationEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestKnowledgeFederationReporter:
    def test_export_json(self):
        report = KnowledgeFederationReport(report_id="KF-TEST-001")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = KnowledgeFederationReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)

    def test_export_markdown(self):
        report = KnowledgeFederationReport(report_id="KF-TEST-002", summary="Federation test summary.")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = KnowledgeFederationReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
