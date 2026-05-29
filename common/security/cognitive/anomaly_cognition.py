"""security/cognitive/anomaly_cognition — multi-layer anomaly cognition engine"""

from __future__ import annotations

import uuid

from common.security.cognitive.schemas import MultiLayerAnomaly


class MultiLayerAnomalyCognition:
    """Detects anomalies across infrastructure, model, data, and access layers."""

    def detect(self, data: dict | None = None) -> dict:
        data = data or {}
        layers = data.get("layers", ["infrastructure", "model", "data", "access"])
        events = data.get("events", [])

        anomalies: list[dict] = []
        for layer in layers:
            layer_events = [e for e in events if e.get("layer") == layer]
            anomaly_score = min(100.0, len(layer_events) * 15.0)
            anomalies.append({
                "affected_layer": layer,
                "anomaly_type": "spike" if anomaly_score > 30 else "baseline",
                "anomaly_score": anomaly_score,
                "correlated_events": [e.get("event_id", "") for e in layer_events],
                "cross_layer_propagation": anomaly_score > 50,
            })

        return {
            "total_anomalies": len([a for a in anomalies if a["anomaly_score"] > 0]),
            "anomalies": anomalies,
        }

    def to_schema(self, result: dict) -> MultiLayerAnomaly:
        anomalies = result.get("anomalies", [{}])
        a = anomalies[0] if anomalies else {}
        return MultiLayerAnomaly(
            anomaly_id=f"CS-MLA-{uuid.uuid4().hex[:8]}",
            affected_layer=a.get("affected_layer", "infrastructure"),
            anomaly_type=a.get("anomaly_type", "unknown"),
            anomaly_score=a.get("anomaly_score", 0.0),
            correlated_events=a.get("correlated_events", []),
            cross_layer_propagation=a.get("cross_layer_propagation", False),
        )
