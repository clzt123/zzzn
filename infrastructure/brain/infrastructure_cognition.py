"""infrastructure/brain/infrastructure_cognition.py — InfrastructureCognitionAnalyzer"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from infrastructure.brain.schemas import InfrastructureCognition


class InfrastructureCognitionAnalyzer:
    """Analyzes infrastructure metrics and produces a cognitive assessment."""

    def cognize(self, data: dict[str, Any]) -> dict[str, Any]:
        """Analyze infrastructure metrics and return a cognition result dict."""
        nodes = data.get("nodes", [])
        healthy = sum(1 for n in nodes if n.get("status") == "healthy")
        degraded = sum(1 for n in nodes if n.get("status") == "degraded")
        failed = sum(1 for n in nodes if n.get("status") == "failed")

        cpu = data.get("cpu_utilization_percent", 0.0)
        mem = data.get("memory_utilization_percent", 0.0)
        disk = data.get("disk_utilization_percent", 0.0)
        net = data.get("network_throughput_mbps", 0.0)

        anomalies: list[str] = []
        recommendations: list[str] = []

        if cpu > 90:
            anomalies.append("High CPU utilization")
            recommendations.append("Scale compute resources or distribute load")
        if mem > 90:
            anomalies.append("High memory utilization")
            recommendations.append("Increase memory allocation or offload workloads")
        if disk > 85:
            anomalies.append("High disk utilization")
            recommendations.append("Expand storage or archive old data")
        if failed > 0:
            anomalies.append(f"{failed} failed node(s) detected")
            recommendations.append("Restore failed nodes and investigate root cause")

        total = healthy + degraded + failed
        health_score = (healthy / max(total, 1)) * 100.0

        return {
            "timestamp": datetime.utcnow(),
            "cpu_utilization_percent": cpu,
            "memory_utilization_percent": mem,
            "disk_utilization_percent": disk,
            "network_throughput_mbps": net,
            "active_nodes": healthy,
            "degraded_nodes": degraded,
            "failed_nodes": failed,
            "overall_health_score": round(health_score, 2),
            "anomalies_detected": anomalies,
            "recommendations": recommendations,
        }

    def to_schema(self, result: dict[str, Any]) -> InfrastructureCognition:
        """Convert a cognition result dict to an InfrastructureCognition schema."""
        return InfrastructureCognition(**result)
