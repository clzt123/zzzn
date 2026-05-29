"""engine â?federated reliability engine (singleton)"""

from __future__ import annotations

import threading

from operations.reliability.federated.anomaly_propagation import GlobalAnomalyPropagationDetector
from operations.reliability.federated.cascading import CascadingFailurePredictor
from operations.reliability.federated.cluster_health import FactoryClusterHealthAnalyzer
from operations.reliability.federated.federation_health import FederationHealthIndexer
from operations.reliability.federated.global_score import GlobalReliabilityScorer
from operations.reliability.federated.propagation import PropagationRiskAnalyzer
from operations.reliability.federated.risk_matrix import RegionRiskMatrixBuilder
from operations.reliability.federated.schemas import FederatedReliabilityReport


class FederatedReliabilityEngine:
    """Singleton engine that composes all federated reliability analyzers."""

    _instance: FederatedReliabilityEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.scorer = GlobalReliabilityScorer()
        self.risk_builder = RegionRiskMatrixBuilder()
        self.propagation_analyzer = PropagationRiskAnalyzer()
        self.health_indexer = FederationHealthIndexer()
        self.cluster_analyzer = FactoryClusterHealthAnalyzer()
        self.cascading_predictor = CascadingFailurePredictor()
        self.anomaly_detector = GlobalAnomalyPropagationDetector()

    @classmethod
    def get_instance(cls) -> FederatedReliabilityEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> FederatedReliabilityReport:
        if data is None:
            data = {}

        region_scores: dict[str, float] = data.get("region_scores", {})
        weights: dict[str, float] | None = data.get("weights", None)
        risk_matrices_data: list[dict] = data.get("risk_matrices", [])
        propagation_graphs: list[dict] = data.get("propagation_graphs", [])
        factory_clusters: list[dict] = data.get("factory_clusters", [])
        cascading_triggers: list[dict] = data.get("cascading_triggers", [])
        region_anomalies: list[dict] = data.get("region_anomalies", [])

        # 1. Global scores
        global_score = self.scorer.compute(region_scores, weights)

        # 2. Risk matrices
        risk_matrices = []
        for rm_data in risk_matrices_data:
            matrix = self.risk_builder.build(
                region_id=rm_data.get("region_id", ""),
                risk_dimensions=rm_data.get("risk_dimensions", {}),
            )
            risk_matrices.append(matrix)

        # 3. Propagation risks
        propagation_risks = []
        for pg_data in propagation_graphs:
            risk = self.propagation_analyzer.analyze(
                source_region=pg_data.get("source_region", ""),
                dependency_graph=pg_data.get("dependency_graph", {}),
                failure_prob=pg_data.get("failure_prob", 0.0),
            )
            propagation_risks.append(risk)

        # 4. Federation health indices
        health_indices = []
        if region_scores:
            factory_cluster_scores: dict[str, float] = {}
            for fc in factory_clusters:
                for f_id, f_score in fc.get("scores", {}).items():
                    factory_cluster_scores[f_id] = f_score
            health_index = self.health_indexer.compute(region_scores, factory_cluster_scores)
            health_indices.append(health_index)

        # 5. Cluster healths
        cluster_healths = []
        for fc_data in factory_clusters:
            ch = self.cluster_analyzer.analyze(
                factory_ids=fc_data.get("factory_ids", []),
                scores=fc_data.get("scores", {}),
            )
            cluster_healths.append(ch)

        # 6. Cascading predictions
        cascading_predictions = []
        for ct_data in cascading_triggers:
            pred = self.cascading_predictor.predict(
                trigger_region=ct_data.get("trigger_region", ""),
                dependency_graph=ct_data.get("dependency_graph", {}),
                failure_prob=ct_data.get("failure_prob", 0.5),
            )
            cascading_predictions.append(pred)

        # 7. Anomaly detections
        anomaly_detections = []
        for ra_data in region_anomalies:
            result = self.anomaly_detector.detect(
                anomaly_signature=ra_data.get("anomaly_signature", "unknown"),
                source_region=ra_data.get("source_region", ""),
                region_anomalies=ra_data.get("region_anomalies", {}),
                threshold=ra_data.get("threshold", 0.6),
            )
            if result is not None:
                anomaly_detections.append(result)

        # Determine overall status
        overall_status = self._determine_overall_status(
            global_score, risk_matrices, health_indices, cluster_healths
        )

        # Build summary
        summary = self._build_summary(
            global_score, risk_matrices, propagation_risks,
            health_indices, cluster_healths, cascading_predictions, anomaly_detections,
        )

        return FederatedReliabilityReport(
            global_scores=[global_score],
            risk_matrices=risk_matrices,
            propagation_risks=propagation_risks,
            health_indices=health_indices,
            cross_region_scores=[],
            cluster_healths=cluster_healths,
            cascading_predictions=cascading_predictions,
            anomaly_detections=anomaly_detections,
            summary=summary,
            overall_status=overall_status,
        )

    @staticmethod
    def _determine_overall_status(
        global_score,
        risk_matrices: list,
        health_indices: list,
        cluster_healths: list,
    ) -> str:
        # Check for critical conditions
        critical_risks = [m for m in risk_matrices if m.risk_level == "critical"]
        if critical_risks:
            return "critical"

        if health_indices and not health_indices[0].healthy:
            return "critical"

        critical_clusters = [c for c in cluster_healths if c.status == "critical"]
        if critical_clusters:
            return "critical"

        # Check for degraded conditions
        if global_score.score < 60:
            return "degraded"

        degraded_clusters = [c for c in cluster_healths if c.status == "degraded"]
        if degraded_clusters:
            return "degraded"

        high_risks = [m for m in risk_matrices if m.risk_level == "high"]
        if high_risks:
            return "degraded"

        # Healthy
        if global_score.score >= 80 and (health_indices and health_indices[0].healthy):
            return "healthy"

        return "healthy"

    @staticmethod
    def _build_summary(
        global_score,
        risk_matrices: list,
        propagation_risks: list,
        health_indices: list,
        cluster_healths: list,
        cascading_predictions: list,
        anomaly_detections: list,
    ) -> str:
        parts: list[str] = []
        parts.append(f"Global Score: {global_score.score:.1f}/100 ({global_score.trend})")

        if risk_matrices:
            parts.append(f"Risk Matrices: {len(risk_matrices)} region(s) assessed")
            critical = [m for m in risk_matrices if m.risk_level == "critical"]
            if critical:
                parts.append(f"CRITICAL: {', '.join(m.region_id for m in critical)}")

        if propagation_risks:
            total_at_risk = sum(p.at_risk_regions.__len__() for p in propagation_risks)
            parts.append(f"Propagation Risks: {total_at_risk} region(s) at risk")

        if health_indices:
            hi = health_indices[0]
            status = "Healthy" if hi.healthy else "Unhealthy"
            parts.append(f"Federation Health: {hi.overall_health_score:.1f}/100 ({status})")
            if hi.degradation_count > 0:
                parts.append(f"Degradations: {hi.degradation_count}")

        if cluster_healths:
            parts.append(f"Clusters: {len(cluster_healths)} assessed")
            unhealthy = [c for c in cluster_healths if c.status != "healthy"]
            if unhealthy:
                parts.append(f"Unhealthy Clusters: {len(unhealthy)}")

        if cascading_predictions:
            parts.append(f"Cascading Predictions: {len(cascading_predictions)}")

        if anomaly_detections:
            parts.append(f"Anomaly Detections: {len(anomaly_detections)}")

        return "; ".join(parts)
