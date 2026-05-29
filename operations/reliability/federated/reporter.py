"""reporter â?federated reliability report export"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

from operations.reliability.federated.schemas import FederatedReliabilityReport


class FederatedReliabilityReporter:
    """Exports federated reliability reports to JSON and Markdown formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = output_dir

    def export_json(self, report: FederatedReliabilityReport) -> str:
        output_path = Path(self.output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        filename = f"{report.report_id}.json"
        file_path = output_path / filename

        with open(str(file_path), "w", encoding="utf-8") as f:
            json.dump(report.model_dump(), f, indent=2, default=str)

        return str(file_path)

    def export_markdown(self, report: FederatedReliabilityReport) -> str:
        output_path = Path(self.output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        filename = f"{report.report_id}.md"
        file_path = output_path / filename

        lines: list[str] = []
        lines.append(f"# Federated Reliability Report")
        lines.append(f"")
        lines.append(f"**Report ID:** {report.report_id}")
        lines.append(f"**Overall Status:** {report.overall_status}")
        lines.append(f"**Summary:** {report.summary}")
        lines.append(f"")

        # Global Scores
        lines.append(f"## Global Reliability Scores")
        for gs in report.global_scores:
            lines.append(f"- **Score:** {gs.score:.2f}/100")
            lines.append(f"  - Regions Assessed: {gs.regions_assessed}")
            lines.append(f"  - Trend: {gs.trend}")
            lines.append(f"  - Composite Weight: {gs.composite_weight}")
            lines.append(f"  - Generated: {gs.generated_at.isoformat()}")
        lines.append(f"")

        # Risk Matrices
        lines.append(f"## Region Risk Matrices")
        if report.risk_matrices:
            for rm in report.risk_matrices:
                lines.append(f"### {rm.region_id}")
                lines.append(f"- **Risk Level:** {rm.risk_level}")
                lines.append(f"- **Overall Score:** {rm.overall_risk_score:.4f}")
                lines.append(f"- **Dimensions:**")
                for dim, val in rm.risk_dimensions.items():
                    lines.append(f"  - {dim}: {val:.4f}")
        else:
            lines.append(f"*No risk matrices available*")
        lines.append(f"")

        # Propagation Risks
        lines.append(f"## Propagation Risks")
        if report.propagation_risks:
            for pr in report.propagation_risks:
                lines.append(f"### Source: {pr.source_region}")
                lines.append(f"- **Propagation Probability:** {pr.propagation_probability:.4f}")
                lines.append(f"- **At-Risk Regions:** {', '.join(pr.at_risk_regions) if pr.at_risk_regions else 'None'}")
                lines.append(f"- **Estimated Impact Scope:** {pr.estimated_impact_scope}")
        else:
            lines.append(f"*No propagation risks identified*")
        lines.append(f"")

        # Federation Health
        lines.append(f"## Federation Health Indices")
        if report.health_indices:
            for hi in report.health_indices:
                lines.append(f"- **Overall Health Score:** {hi.overall_health_score:.2f}/100")
                lines.append(f"- **Healthy:** {hi.healthy}")
                lines.append(f"- **Degradation Count:** {hi.degradation_count}")
                lines.append(f"- **Region Scores:**")
                for region, score in hi.region_scores.items():
                    lines.append(f"  - {region}: {score:.2f}")
                if hi.factory_cluster_scores:
                    lines.append(f"- **Factory Cluster Scores:**")
                    for fc, score in hi.factory_cluster_scores.items():
                        lines.append(f"  - {fc}: {score:.2f}")
        else:
            lines.append(f"*No health indices available*")
        lines.append(f"")

        # Cluster Healths
        lines.append(f"## Factory Cluster Health")
        if report.cluster_healths:
            for ch in report.cluster_healths:
                lines.append(f"### Cluster: {ch.cluster_id}")
                lines.append(f"- **Status:** {ch.status}")
                lines.append(f"- **Cluster Score:** {ch.cluster_score:.2f}/100")
                lines.append(f"- **Best Performer:** {ch.best_performer}")
                lines.append(f"- **Worst Performer:** {ch.worst_performer}")
                lines.append(f"- **Member Scores:**")
                for fid, score in ch.member_scores.items():
                    lines.append(f"  - {fid}: {score:.2f}")
        else:
            lines.append(f"*No cluster health data available*")
        lines.append(f"")

        # Cascading Predictions
        lines.append(f"## Cascading Failure Predictions")
        if report.cascading_predictions:
            for cp in report.cascading_predictions:
                lines.append(f"### Trigger: {cp.trigger_region}")
                lines.append(f"- **Cascade Probability:** {cp.cascade_probability:.4f}")
                lines.append(f"- **Cascade Path:** {' -> '.join(cp.predicted_cascade_path)}")
                lines.append(f"- **Est. Time to Cascade:** {cp.estimated_time_to_cascade_seconds}s")
                lines.append(f"- **Mitigations:**")
                for action in cp.mitigation_actions:
                    lines.append(f"  - {action}")
        else:
            lines.append(f"*No cascading predictions available*")
        lines.append(f"")

        # Anomaly Detections
        lines.append(f"## Global Anomaly Propagation Detections")
        if report.anomaly_detections:
            for ad in report.anomaly_detections:
                lines.append(f"### {ad.anomaly_signature}")
                lines.append(f"- **Source Region:** {ad.source_region}")
                lines.append(f"- **Anomaly Type:** {ad.anomaly_type}")
                lines.append(f"- **Cross-Region Correlation:** {ad.cross_region_correlation:.4f}")
                lines.append(f"- **Propagated To:** {', '.join(ad.propagated_to_regions) if ad.propagated_to_regions else 'None'}")
                lines.append(f"- **Detected At:** {ad.detected_at.isoformat()}")
        else:
            lines.append(f"*No anomaly detections available*")
        lines.append(f"")

        content = "\n".join(lines)

        with open(str(file_path), "w", encoding="utf-8") as f:
            f.write(content)

        return str(file_path)
