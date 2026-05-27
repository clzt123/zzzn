from __future__ import annotations

import json
import os
from typing import Any

from .schemas import RealityTelemetryReport


class RealityTelemetryReporter:
    def __init__(self, output_dir: str | None = None) -> None:
        self.output_dir: str = output_dir or os.getcwd()

    def _make_filename(self, report: RealityTelemetryReport, ext: str) -> str:
        safe_id = report.report_id.replace(":", "-")
        return os.path.join(self.output_dir, f"{safe_id}.{ext}")

    def export_json(self, report: RealityTelemetryReport, filename: str | None = None) -> str:
        filepath = filename or self._make_filename(report, "json")
        data: dict[str, Any] = {
            "report_id": report.report_id,
            "generated_at": report.generated_at.isoformat(),
            "summary": report.summary,
            "overall_telemetry_score": report.overall_telemetry_score,
        }
        if report.telemetry_ingestion:
            data["telemetry_ingestion"] = report.telemetry_ingestion.model_dump()
        else:
            data["telemetry_ingestion"] = None
        if report.drift_convergence:
            data["drift_convergence"] = report.drift_convergence.model_dump()
        else:
            data["drift_convergence"] = None
        if report.signal_normalization:
            data["signal_normalization"] = report.signal_normalization.model_dump()
        else:
            data["signal_normalization"] = None
        if report.human_feedback_correlation:
            data["human_feedback_correlation"] = report.human_feedback_correlation.model_dump()
        else:
            data["human_feedback_correlation"] = None
        if report.factory_behavior_fingerprint:
            data["factory_behavior_fingerprint"] = report.factory_behavior_fingerprint.model_dump()
        else:
            data["factory_behavior_fingerprint"] = None
        if report.live_anomaly_stream:
            data["live_anomaly_stream"] = report.live_anomaly_stream.model_dump()
        else:
            data["live_anomaly_stream"] = None
        if report.reality_consistency_score:
            data["reality_consistency_score"] = report.reality_consistency_score.model_dump()
        else:
            data["reality_consistency_score"] = None

        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        return filepath

    def export_markdown(self, report: RealityTelemetryReport, filename: str | None = None) -> str:
        filepath = filename or self._make_filename(report, "md")
        parts: list[str] = []
        parts.append("# RealityTelemetry Simulation Report")
        parts.append("")
        parts.append(f"**Report ID:** {report.report_id}")
        parts.append(f"**Generated At:** {report.generated_at.isoformat()}")
        parts.append(f"**Overall Score:** {(report.overall_telemetry_score if report.overall_telemetry_score is not None else 0.0):.2f}")
        parts.append(f"**Summary:** {report.summary}")
        parts.append("")

        if report.telemetry_ingestion:
            ti = report.telemetry_ingestion
            parts.append("## Telemetry Ingestion")
            parts.append(f"- Ingestion Rate: {(ti.ingestion_rate if ti else 0.0):.2f}")
            parts.append(f"- Source Streams Count: {len(ti.source_streams) if ti.source_streams else 0}")
            parts.append(f"- Batch Size: {(ti.batch_size if ti else 0)}")
            parts.append(f"- Data Freshness (ms): {(ti.data_freshness_ms if ti else 0.0):.2f}")
            parts.append("")

        if report.drift_convergence:
            dc = report.drift_convergence
            parts.append("## Drift Convergence")
            parts.append(f"- Drift Detected: {(dc.drift_detected if dc else False)}")
            parts.append(f"- Drift Magnitude: {(dc.drift_magnitude if dc else 0.0):.2f}")
            parts.append(f"- Convergence Rate: {(dc.convergence_rate if dc else 0.0):.2f}")
            parts.append(f"- Convergence Steps: {(dc.convergence_steps if dc else 0)}")
            parts.append("")

        if report.signal_normalization:
            sn = report.signal_normalization
            parts.append("## Signal Normalization")
            parts.append(f"- Raw Signal Count: {(sn.raw_signal_count if sn else 0)}")
            parts.append(f"- Normalized Signals Count: {len(sn.normalized_signals) if sn.normalized_signals else 0}")
            parts.append(f"- Normalization Confidence: {(sn.normalization_confidence if sn else 0.0):.2f}")
            hash_prefix = (sn.signal_hash[:12] if sn.signal_hash else "")
            parts.append(f"- Signal Hash (prefix): {hash_prefix}")
            parts.append("")

        if report.human_feedback_correlation:
            hfc = report.human_feedback_correlation
            parts.append("## Human Feedback Correlation")
            parts.append(f"- Feedback Samples: {(hfc.feedback_samples if hfc else 0)}")
            parts.append(f"- Correlation Score: {(hfc.correlation_score if hfc else 0.0):.2f}")
            parts.append(f"- Feedback Labels Count: {len(hfc.feedback_labels) if hfc.feedback_labels else 0}")
            parts.append(f"- Correlation Strength: {(hfc.correlation_strength if hfc else 0.0):.2f}")
            parts.append("")

        if report.factory_behavior_fingerprint:
            fbf = report.factory_behavior_fingerprint
            parts.append("## Factory Behavior Fingerprint")
            parts.append(f"- Factory Signatures Count: {len(fbf.factory_signatures) if fbf.factory_signatures else 0}")
            hash_prefix = (fbf.fingerprint_hash[:12] if fbf.fingerprint_hash else "")
            parts.append(f"- Fingerprint Hash (prefix): {hash_prefix}")
            parts.append(f"- Behavior Stability: {(fbf.behavior_stability if fbf else 0.0):.2f}")
            parts.append(f"- Anomaly Deviation: {(fbf.anomaly_deviation if fbf else 0.0):.2f}")
            parts.append("")

        if report.live_anomaly_stream:
            las = report.live_anomaly_stream
            parts.append("## Live Anomaly Stream")
            parts.append(f"- Anomaly Count: {(las.anomaly_count if las else 0)}")
            parts.append(f"- Anomaly Types Count: {len(las.anomaly_types) if las.anomaly_types else 0}")
            parts.append(f"- Stream Integrity: {(las.stream_integrity if las else 0.0):.2f}")
            hash_prefix = (las.last_anomaly_hash[:12] if las.last_anomaly_hash else "")
            parts.append(f"- Last Anomaly Hash (prefix): {hash_prefix}")
            parts.append("")

        if report.reality_consistency_score:
            rcs = report.reality_consistency_score
            parts.append("## Reality Consistency Score")
            parts.append(f"- Overall Consistency: {(rcs.overall_consistency if rcs else 0.0):.2f}")
            parts.append(f"- Signal Consistency: {(rcs.signal_consistency if rcs else 0.0):.2f}")
            parts.append(f"- Feedback Consistency: {(rcs.feedback_consistency if rcs else 0.0):.2f}")
            parts.append(f"- Drift Alignment: {(rcs.drift_alignment if rcs else 0.0):.2f}")
            parts.append("")

        content = "\n".join(parts)
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return filepath

    def export_html(self, report: RealityTelemetryReport, filename: str | None = None) -> str:
        filepath = filename or self._make_filename(report, "html")
        html_parts: list[str] = []
        html_parts.append("<html>")
        html_parts.append("<head>")
        html_parts.append("<title>RealityTelemetry Simulation Report</title>")
        html_parts.append("<style>")
        html_parts.append("body { font-family: sans-serif; margin: 2em; }")
        html_parts.append("table { border-collapse: collapse; margin-bottom: 1em; }")
        html_parts.append("td, th { border: 1px solid #ccc; padding: 6px 12px; }")
        html_parts.append("h2 { margin-top: 1.5em; }")
        html_parts.append(".score { font-weight: bold; }")
        html_parts.append("</style>")
        html_parts.append("</head>")
        html_parts.append("<body>")
        html_parts.append("<h1>RealityTelemetry Simulation Report</h1>")
        html_parts.append(f"<p><strong>Report ID:</strong> {report.report_id}</p>")
        html_parts.append(f"<p><strong>Generated At:</strong> {report.generated_at.isoformat()}</p>")
        overall = report.overall_telemetry_score if report.overall_telemetry_score else 0.0
        html_parts.append(f"<p><strong>Overall Score:</strong> <span class=\"score\">{overall:.2f}</span></p>")
        html_parts.append(f"<p><strong>Summary:</strong> {report.summary}</p>")

        def _add_table(title: str, rows: list[tuple[str, str]]) -> None:
            html_parts.append(f"<h2>{title}</h2>")
            html_parts.append("<table>")
            for key, value in rows:
                html_parts.append(f"<tr><td>{key}</td><td>{value}</td></tr>")
            html_parts.append("</table>")

        if report.telemetry_ingestion:
            ti = report.telemetry_ingestion
            _add_table("Telemetry Ingestion", [
                ("Ingestion Rate", f"{(ti.ingestion_rate if ti else 0.0):.2f}"),
                ("Source Streams Count", str(len(ti.source_streams) if ti.source_streams else 0)),
                ("Batch Size", str(ti.batch_size if ti else 0)),
                ("Data Freshness (ms)", f"{(ti.data_freshness_ms if ti else 0.0):.2f}"),
            ])

        if report.drift_convergence:
            dc = report.drift_convergence
            _add_table("Drift Convergence", [
                ("Drift Detected", str(dc.drift_detected if dc else False)),
                ("Drift Magnitude", f"{(dc.drift_magnitude if dc else 0.0):.2f}"),
                ("Convergence Rate", f"{(dc.convergence_rate if dc else 0.0):.2f}"),
                ("Convergence Steps", str(dc.convergence_steps if dc else 0)),
            ])

        if report.signal_normalization:
            sn = report.signal_normalization
            _add_table("Signal Normalization", [
                ("Raw Signal Count", str(sn.raw_signal_count if sn else 0)),
                ("Normalized Signals Count", str(len(sn.normalized_signals) if sn.normalized_signals else 0)),
                ("Normalization Confidence", f"{(sn.normalization_confidence if sn else 0.0):.2f}"),
                ("Signal Hash (prefix)", (sn.signal_hash[:12] if sn.signal_hash else "")),
            ])

        if report.human_feedback_correlation:
            hfc = report.human_feedback_correlation
            _add_table("Human Feedback Correlation", [
                ("Feedback Samples", str(hfc.feedback_samples if hfc else 0)),
                ("Correlation Score", f"{(hfc.correlation_score if hfc else 0.0):.2f}"),
                ("Feedback Labels Count", str(len(hfc.feedback_labels) if hfc.feedback_labels else 0)),
                ("Correlation Strength", f"{(hfc.correlation_strength if hfc else 0.0):.2f}"),
            ])

        if report.factory_behavior_fingerprint:
            fbf = report.factory_behavior_fingerprint
            _add_table("Factory Behavior Fingerprint", [
                ("Factory Signatures Count", str(len(fbf.factory_signatures) if fbf.factory_signatures else 0)),
                ("Fingerprint Hash (prefix)", (fbf.fingerprint_hash[:12] if fbf.fingerprint_hash else "")),
                ("Behavior Stability", f"{(fbf.behavior_stability if fbf else 0.0):.2f}"),
                ("Anomaly Deviation", f"{(fbf.anomaly_deviation if fbf else 0.0):.2f}"),
            ])

        if report.live_anomaly_stream:
            las = report.live_anomaly_stream
            _add_table("Live Anomaly Stream", [
                ("Anomaly Count", str(las.anomaly_count if las else 0)),
                ("Anomaly Types Count", str(len(las.anomaly_types) if las.anomaly_types else 0)),
                ("Stream Integrity", f"{(las.stream_integrity if las else 0.0):.2f}"),
                ("Last Anomaly Hash (prefix)", (las.last_anomaly_hash[:12] if las.last_anomaly_hash else "")),
            ])

        if report.reality_consistency_score:
            rcs = report.reality_consistency_score
            _add_table("Reality Consistency Score", [
                ("Overall Consistency", f"{(rcs.overall_consistency if rcs else 0.0):.2f}"),
                ("Signal Consistency", f"{(rcs.signal_consistency if rcs else 0.0):.2f}"),
                ("Feedback Consistency", f"{(rcs.feedback_consistency if rcs else 0.0):.2f}"),
                ("Drift Alignment", f"{(rcs.drift_alignment if rcs else 0.0):.2f}"),
            ])

        # Grafana-style JSON dashboard section
        if report.telemetry_ingestion:
            ti = report.telemetry_ingestion
            ingestion_rate_val = ti.ingestion_rate if ti else 0.0
            grafana_dashboard: dict[str, Any] = {
                "dashboard": {
                    "title": "RealityTelemetry Simulation Report",
                    "panels": [
                        {
                            "title": "Ingestion Rate",
                            "type": "gauge",
                            "value": ingestion_rate_val,
                            "max": 100,
                        },
                        {
                            "title": "Overall Telemetry Score",
                            "type": "gauge",
                            "value": overall,
                            "max": 100,
                        },
                    ],
                }
            }
            html_parts.append("<h2>Grafana Dashboard (JSON)</h2>")
            html_parts.append("<pre>")
            html_parts.append(json.dumps(grafana_dashboard, indent=2))
            html_parts.append("</pre>")

        html_parts.append("</body>")
        html_parts.append("</html>")

        content = "\n".join(html_parts)
        os.makedirs(os.path.dirname(filepath) or ".", exist_ok=True)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return filepath
