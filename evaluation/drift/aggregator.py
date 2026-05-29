"""evaluation/drift/aggregator — composes all drift detectors into a unified report"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from evaluation.drift.schemas import (
    AggregatedDriftReport,
    DriftAlert,
)
from evaluation.drift.anomaly import AnomalyScorer
from evaluation.drift.embedding import EmbeddingDriftDetector
from evaluation.drift.hallucination import HallucinationDriftDetector
from evaluation.drift.rca_degradation import RCADegradationScorer
from evaluation.drift.prompt_behavior import PromptBehaviorDriftDetector
from evaluation.drift.tool_selection import ToolSelectionDriftDetector
from evaluation.drift.tenant import TenantDriftDetector
from evaluation.drift.window import RollingWindowAnalyzer
from evaluation.drift.seasonal import SeasonalBaselineModeler


class DriftAggregator:
    """Aggregates results from all drift detectors into a unified AggregatedDriftReport."""

    def __init__(self):
        self.anomaly_scorer = AnomalyScorer()
        self.embedding_detector = EmbeddingDriftDetector()
        self.hallucination_detector = HallucinationDriftDetector()
        self.rca_scorer = RCADegradationScorer()
        self.prompt_detector = PromptBehaviorDriftDetector()
        self.tool_detector = ToolSelectionDriftDetector()
        self.tenant_detector = TenantDriftDetector(self.anomaly_scorer)
        self.window_analyzer = RollingWindowAnalyzer()
        self.seasonal_modeler = SeasonalBaselineModeler()

        self._detectors: dict[str, object] = {
            "embedding": self.embedding_detector,
            "hallucination": self.hallucination_detector,
            "rca_degradation": self.rca_scorer,
            "prompt_behavior": self.prompt_detector,
            "tool_selection": self.tool_detector,
            "tenant": self.tenant_detector,
            "window": self.window_analyzer,
            "seasonal": self.seasonal_modeler,
        }

    @staticmethod
    def _generate_report_id() -> str:
        ts = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
        short_hash = hashlib.sha256(str(uuid.uuid4()).encode()).hexdigest()[:8]
        return f"DRIFT-{ts}-{short_hash}"

    def run_all(
        self,
        *,
        embedding_current: dict[str, list[float]] | None = None,
        hallucination_series: list[float] | None = None,
        hallucination_labels: list[str] | None = None,
        pass_rate_series: list[float] | None = None,
        citation_series: list[float] | None = None,
        historical_embeddings: list[list[float]] | None = None,
        current_embedding: list[float] | None = None,
        historical_tool_dist: dict[str, float] | None = None,
        current_tool_dist: dict[str, float] | None = None,
        tenant_data: list[dict] | None = None,
        window_timestamps: list[datetime] | None = None,
        window_values: list[float] | None = None,
    ) -> AggregatedDriftReport:
        """Run all configured detectors and produce an aggregated report."""
        alerts: list[DriftAlert] = []

        # Embedding drift
        embedding_result = None
        if embedding_current is not None:
            self.embedding_detector.reference_embeddings = embedding_current
            embedding_result = self.embedding_detector.detect(embedding_current)
            if embedding_result.drift_detected:
                alerts.append(DriftAlert(
                    alert_id=f"DRIFT-EMB-{self._generate_report_id()}",
                    detector="embedding",
                    severity="warning",
                    message=f"Embedding drift: mean_similarity={embedding_result.mean_similarity}",
                    threshold_breached=embedding_result.threshold,
                ))

        # Hallucination drift
        hallucination_result = None
        if hallucination_series and hallucination_labels:
            hallucination_result = self.hallucination_detector.detect(hallucination_series, hallucination_labels)
            if hallucination_result.threshold_breach:
                alerts.append(DriftAlert(
                    alert_id=f"DRIFT-HAL-{self._generate_report_id()}",
                    detector="hallucination",
                    severity="critical",
                    message=f"Hallucination acceleration: slope={hallucination_result.current_slope}",
                    threshold_breached=hallucination_result.current_slope,
                ))

        # RCA degradation
        rca_degradation = 0.0
        if pass_rate_series or citation_series:
            rca_degradation = self.rca_scorer.score(
                pass_rate_series or [],
                hallucination_series or [],
                citation_series or [],
            )

        # Prompt behavior drift
        prompt_result = None
        if historical_embeddings and current_embedding:
            prompt_result = self.prompt_detector.detect(historical_embeddings, current_embedding)
            if prompt_result.drift_detected:
                alerts.append(DriftAlert(
                    alert_id=f"DRIFT-PMT-{self._generate_report_id()}",
                    detector="prompt_behavior",
                    severity="warning",
                    message=f"Prompt drift: shift={prompt_result.shift_magnitude}",
                    threshold_breached=prompt_result.threshold,
                ))

        # Tool selection drift
        tool_result = None
        if historical_tool_dist and current_tool_dist:
            tool_result = self.tool_detector.detect(historical_tool_dist, current_tool_dist)
            if tool_result.drift_detected:
                alerts.append(DriftAlert(
                    alert_id=f"DRIFT-TOL-{self._generate_report_id()}",
                    detector="tool_selection",
                    severity="info",
                    message=f"Tool drift: JS={tool_result.js_divergence}, added={tool_result.added_tools}, removed={tool_result.removed_tools}",
                    threshold_breached=tool_result.threshold,
                ))

        # Tenant drift
        tenant_drifts = []
        if tenant_data:
            for entry in tenant_data:
                result = self.tenant_detector.detect(
                    tenant_id=entry["tenant_id"],
                    metric_name=entry.get("metric_name", "unknown"),
                    historical_values=entry.get("historical_values", []),
                    current_value=entry.get("current_value", 0.0),
                )
                tenant_drifts.append(result)
                if result.drift_detected:
                    alerts.append(DriftAlert(
                        alert_id=f"DRIFT-TNT-{self._generate_report_id()}",
                        detector="tenant",
                        severity="warning",
                        message=f"Tenant {result.tenant_id} drift: {result.metric_name}={result.current_value}",
                        threshold_breached=abs(result.deviation),
                    ))

        # Rolling windows
        rolling_windows = []
        if window_timestamps and window_values:
            rolling_windows = self.window_analyzer.compute_windows(window_timestamps, window_values)

        # Build summary
        summary_parts = []
        if embedding_result and embedding_result.drift_detected:
            summary_parts.append("Embedding drift detected")
        if hallucination_result and hallucination_result.drift_detected:
            summary_parts.append("Hallucination drift detected")
        if rca_degradation > 0.1:
            summary_parts.append(f"RCA degradation: {rca_degradation:.2%}")
        if not summary_parts:
            summary_parts.append("No significant drift detected")

        return AggregatedDriftReport(
            report_id=self._generate_report_id(),
            embedding_drift=embedding_result,
            hallucination_drift=hallucination_result,
            rca_degradation=rca_degradation,
            tool_selection_drift=tool_result,
            prompt_behavior_drift=prompt_result,
            tenant_drifts=tenant_drifts,
            rolling_windows=rolling_windows,
            alerts=alerts,
            summary="; ".join(summary_parts),
        )
