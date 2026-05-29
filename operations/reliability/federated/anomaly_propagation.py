"""anomaly_propagation â?global anomaly propagation detection"""

from __future__ import annotations

from operations.reliability.federated.schemas import GlobalAnomalyPropagationDetection


class GlobalAnomalyPropagationDetector:
    """Detects anomalies propagating across regions in a federated system."""

    def detect(
        self,
        anomaly_signature: str,
        source_region: str,
        region_anomalies: dict[str, float],
        threshold: float = 0.6,
    ) -> GlobalAnomalyPropagationDetection | None:
        propagated_to: list[str] = []
        total_correlation = 0.0
        correlated_count = 0

        for region, anomaly_score in region_anomalies.items():
            if region == source_region:
                continue
            if anomaly_score >= threshold:
                propagated_to.append(region)
                total_correlation += anomaly_score
                correlated_count += 1

        if not propagated_to:
            return None

        cross_region_correlation = total_correlation / len(propagated_to) if propagated_to else 0.0
        cross_region_correlation = max(0.0, min(1.0, cross_region_correlation))

        anomaly_type = self._infer_anomaly_type(anomaly_signature)

        return GlobalAnomalyPropagationDetection(
            anomaly_signature=anomaly_signature,
            source_region=source_region,
            propagated_to_regions=propagated_to,
            cross_region_correlation=round(cross_region_correlation, 4),
            anomaly_type=anomaly_type,
        )

    def correlate(
        self, anomalies: list[dict]
    ) -> list[GlobalAnomalyPropagationDetection]:
        detections: list[GlobalAnomalyPropagationDetection] = []

        for entry in anomalies:
            result = self.detect(
                anomaly_signature=entry.get("anomaly_signature", "unknown"),
                source_region=entry.get("source_region", ""),
                region_anomalies=entry.get("region_anomalies", {}),
                threshold=entry.get("threshold", 0.6),
            )
            if result is not None:
                detections.append(result)

        return detections

    @staticmethod
    def _infer_anomaly_type(signature: str) -> str:
        signature_lower = signature.lower()
        if "latency" in signature_lower:
            return "latency"
        if "error" in signature_lower:
            return "error_rate"
        if "cost" in signature_lower:
            return "cost"
        if "saturation" in signature_lower:
            return "saturation"
        return "latency"
