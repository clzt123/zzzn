"""infrastructure/brain/workload_cognition.py — GlobalWorkloadCognitionAnalyzer"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from infrastructure.brain.schemas import GlobalWorkloadCognition


class GlobalWorkloadCognitionAnalyzer:
    """Analyzes global workloads across regions and identifies optimization opportunities."""

    def analyze(self, data: dict[str, Any]) -> dict[str, Any]:
        """Analyze global workload distribution and return a cognition result dict."""
        regions = data.get("regions", {})
        workload_types = data.get("workload_types", {})

        total_workloads = sum(regions.values()) if isinstance(next(iter(regions.values()), None), int) else 0
        if total_workloads == 0:
            total_workloads = sum(v for v in regions.values() if isinstance(v, int))

        active_regions = len([r for r, v in regions.items() if (isinstance(v, int) and v > 0)])

        avg_latency = data.get("average_latency_ms", 120.0)
        throughput = data.get("throughput_requests_per_sec", 5000.0)

        bottleneck_regions: list[str] = []
        for region, count in regions.items():
            if isinstance(count, int) and count > 100:
                bottleneck_regions.append(region)

        idle_capacity = data.get("idle_capacity_percent", 30.0)

        migration_candidates: list[dict[str, Any]] = []
        health_score = 100.0 - (len(bottleneck_regions) * 10.0) - ((avg_latency / 200) * 10.0)

        return {
            "timestamp": datetime.utcnow(),
            "total_workloads": total_workloads,
            "active_regions": active_regions,
            "region_distribution": {k: v for k, v in regions.items() if isinstance(v, int)},
            "workload_types": workload_types,
            "average_latency_ms": avg_latency,
            "throughput_requests_per_sec": throughput,
            "bottleneck_regions": bottleneck_regions,
            "idle_capacity_percent": idle_capacity,
            "migration_candidates": migration_candidates,
            "global_health_score": round(max(0.0, min(100.0, health_score)), 2),
        }

    def to_schema(self, result: dict[str, Any]) -> GlobalWorkloadCognition:
        """Convert a cognition result dict to a GlobalWorkloadCognition schema."""
        return GlobalWorkloadCognition(**result)
