"""security/cognitive/reporter — JSON, MD, HTML, Grafana JSON export for cognitive security reports"""

from __future__ import annotations

import json
from pathlib import Path

from common.security.cognitive.schemas import CognitiveSecurityReport


class CognitiveSecurityReporter:
    """Exports cognitive security reports in JSON, MD, HTML, and Grafana JSON formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: CognitiveSecurityReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: CognitiveSecurityReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"
        lines: list[str] = []
        lines.append(f"# Cognitive Security Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Overall Security Score:** {report.overall_security_score:.1f}%")
        lines.append("")

        if report.threat_reasonings:
            lines.append("## Threat Reasoning")
            for t in report.threat_reasonings:
                lines.append(f"- **{t.threat_category}**: severity={t.severity_score:.1f}, response={t.recommended_response}")
                for step in t.reasoning_chain:
                    lines.append(f"  - {step}")
            lines.append("")

        if report.prompt_attack_intels:
            lines.append("## Prompt Attack Intelligence")
            for p in report.prompt_attack_intels:
                lines.append(f"- Vector: {p.attack_vector} | Severity: {p.severity} | Confidence: {p.detection_confidence:.1f}%")
            lines.append("")

        if report.multi_layer_anomalies:
            lines.append("## Multi-Layer Anomaly Detection")
            for a in report.multi_layer_anomalies:
                lines.append(f"- Layer: {a.affected_layer} | Score: {a.anomaly_score:.1f} | Cross-layer: {a.cross_layer_propagation}")
            lines.append("")

        if report.ai_abuse_patterns:
            lines.append("## AI Abuse Patterns")
            for p in report.ai_abuse_patterns:
                lines.append(f"- {p.abuse_category}: {p.occurrence_count} occurrences, auto-blocked={p.auto_blocked}")
            lines.append("")

        if report.behavioral_drifts:
            lines.append("## Behavioral Drift Scores")
            for d in report.behavioral_drifts:
                lines.append(f"- {d.entity_type}: deviation={d.current_deviation_pct:.2f}%, severity={d.drift_severity}")
            lines.append("")

        if report.intrusion_simulations:
            lines.append("## Cognitive Intrusion Simulations")
            for s in report.intrusion_simulations:
                lines.append(f"- {s.attack_scenario}: success_prob={s.success_probability:.1f}%, gaps={len(s.detected_gaps)}")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: CognitiveSecurityReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"
        sc = report.overall_security_score
        score_color = "green" if sc >= 80 else "orange" if sc >= 50 else "red"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Cognitive Security Report — {report.report_id}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; }}
        .score {{ font-size: 48px; font-weight: bold; color: {score_color}; }}
        .panel {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #fff; }}
    </style>
</head>
<body>
    <h1>Cognitive Security Report</h1>
    <div class="score">{report.overall_security_score:.1f}%</div>
    <p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>
    <div class="panel"><h2>Summary</h2><p>{report.summary}</p></div>
</body>
</html>"""
        path.write_text(html, encoding="utf-8")
        return str(path)

    def export_grafana_json(self, report: CognitiveSecurityReport) -> str:
        path = self.output_dir / f"{report.report_id}-grafana.json"
        panels: list[dict] = []
        panels.append({"title": "Security Score", "type": "gauge", "value": report.overall_security_score, "max": 100})

        if report.threat_reasonings:
            panels.append({"title": "Threat Severity", "type": "gauge", "value": report.threat_reasonings[0].severity_score, "max": 100})

        if report.behavioral_drifts:
            panels.append({"title": "Behavioral Drift", "type": "gauge", "value": report.behavioral_drifts[0].current_deviation_pct, "max": 100})

        grafana_dashboard = {
            "dashboard": {
                "title": f"Cognitive Security — {report.report_id}",
                "panels": panels,
            }
        }
        path.write_text(json.dumps(grafana_dashboard, indent=2), encoding="utf-8")
        return str(path)
