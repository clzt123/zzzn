"""federation/knowledge/engine — singleton knowledge federation engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from federation.knowledge.schemas import (
    ConfidenceDistribution,
    CrossFactoryPattern,
    FederatedInsight,
    FederatedRCACorrelation,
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


class KnowledgeFederationEngine:
    """Singleton engine composing all federated knowledge capabilities."""

    _instance: KnowledgeFederationEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.pattern_learner = CrossFactoryPatternLearner()
        self.rca_correlator = FederatedRCACorrelator()
        self.defect_intel = SharedDefectIntelManager()
        self.embedding_federator = RegionalEmbeddingFederator()
        self.policy_filter = PolicyFilteredExchangeManager()
        self.tenant_aggregator = TenantSafeAggregator()
        self.conflict_resolver = SemanticConflictResolver()
        self.lineage_tracker = KnowledgeLineageTracker()

    @classmethod
    def get_instance(cls) -> KnowledgeFederationEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def federate(self, data: dict | None = None) -> KnowledgeFederationReport:
        data = data or {}

        # Insights
        insights: list[FederatedInsight] = []
        for ins in data.get("insights", []):
            insights.append(FederatedInsight(
                insight_id=ins.get("id", f"ins-{uuid.uuid4().hex[:8]}"),
                source_region=ins.get("region", "unknown"),
                source_factory=ins.get("factory", "unknown"),
                insight_type=ins.get("type", "pattern"),
                confidence=ins.get("confidence", 0.8),
                payload=ins.get("payload", {}),
                tenant_ids=ins.get("tenant_ids", []),
            ))

        # Pattern learning
        patterns = self.pattern_learner.learn(insights)

        # RCA correlation
        rca_correlations = self.rca_correlator.correlate(
            data.get("rca_records", [])
        )

        # Defect intelligence
        defect_shares = []
        for d in data.get("defects", []):
            defect_shares.append(self.defect_intel.share(
                defect_signature=d.get("signature", ""),
                source_region=d.get("region", "unknown"),
                category=d.get("category", "code"),
                description=d.get("description", ""),
                mitigation=d.get("mitigation", ""),
                tenant_ids=d.get("tenant_ids", []),
            ))

        # Embedding federation
        embedding_results = []
        for emb in data.get("embeddings", []):
            embedding_results.append(self.embedding_federator.federate(
                region_embeddings=emb.get("region_embeddings", {}),
                method=emb.get("method", "federated_averaging"),
            ))

        # Policy-filtered exchanges
        exchanges = []
        for ex in data.get("exchanges", []):
            exchanges.append(self.policy_filter.exchange(
                source_region=ex.get("source", "unknown"),
                target_region=ex.get("target", "unknown"),
                insights=[i for i in insights if i.insight_id in ex.get("insight_ids", [])],
            ))

        # Tenant aggregation
        for agg in data.get("tenant_metrics", []):
            for tid, metrics in agg.get("tenants", {}).items():
                for metric_name, value in metrics.items():
                    self.tenant_aggregator.add_metric(tid, metric_name, float(value))
        tenant_aggregations = self.tenant_aggregator.aggregate_all()

        # Conflict resolutions
        conflict_resolutions = self.conflict_resolver.resolve_batch(
            data.get("conflicts", []),
            strategy=data.get("resolution_strategy", "confidence_weighted"),
        )

        # Confidence distribution
        conf_dist = None
        if insights:
            conf_values = [i.confidence for i in insights]
            conf_dist = ConfidenceDistribution(
                distribution_id=f"cd-{uuid.uuid4().hex[:8]}",
                insight_type="aggregated",
                mean_confidence=round(sum(conf_values) / len(conf_values), 4),
                median_confidence=round(sorted(conf_values)[len(conf_values) // 2], 4),
                min_confidence=round(min(conf_values), 4),
                max_confidence=round(max(conf_values), 4),
                sample_count=len(conf_values),
            )

        report_id = f"KF-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return KnowledgeFederationReport(
            report_id=report_id,
            insights=insights,
            patterns=patterns,
            rca_correlations=rca_correlations,
            defect_intelligence=defect_shares,
            embedding_federations=embedding_results,
            exchanges=exchanges,
            tenant_aggregations=tenant_aggregations,
            conflict_resolutions=conflict_resolutions,
            confidence_distribution=conf_dist,
            summary=f"Federated {len(insights)} insights across {len(patterns)} patterns, {len(rca_correlations)} RCA correlations",
            overall_health=self._compute_health(patterns, rca_correlations),
        )

    def _compute_health(
        self,
        patterns: list[CrossFactoryPattern],
        correlations: list[FederatedRCACorrelation],
    ) -> str:
        critical_patterns = sum(1 for p in patterns if p.severity == "critical")
        critical_correlations = sum(1 for c in correlations if c.correlation_strength > 0.8)
        if critical_patterns > 0 or critical_correlations > 0:
            return "critical"
        high_patterns = sum(1 for p in patterns if p.severity == "high")
        if high_patterns > 0 or len(correlations) > 3:
            return "degraded"
        if patterns or correlations:
            return "healthy"
        return "unknown"
