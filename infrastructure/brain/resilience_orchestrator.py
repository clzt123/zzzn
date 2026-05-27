"""infrastructure/brain/resilience_orchestrator.py — RegionalResilienceOrchestrator"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from infrastructure.brain.schemas import RegionalResilienceOrchestration


class RegionalResilienceOrchestrator:
    """Orchestrates regional resilience planning and failover readiness."""

    def orchestrate(self, data: dict[str, Any]) -> dict[str, Any]:
        """Analyze resilience posture and return an orchestration result dict."""
        regions = data.get("regions", {"us-east": "active", "eu-west": "standby"})
        region_states: dict[str, str] = {}
        for k, v in regions.items():
            region_states[k] = str(v) if not isinstance(v, str) else v

        active_count = sum(1 for s in region_states.values() if s == "active")
        standby_count = sum(1 for s in region_states.values() if s == "standby")

        failover_readiness = min(100.0, (standby_count / max(active_count, 1)) * 100.0)
        rpo = data.get("disaster_recovery_rpo_seconds", 300.0)
        rto = data.get("disaster_recovery_rto_seconds", 600.0)

        backup_status = data.get("backup_verification_status", {"daily": "verified", "weekly": "pending"})
        vulnerable_regions = [r for r, s in region_states.items() if s == "degraded"]

        resilience_score = 100.0 - (rpo / 60.0) - (rto / 120.0) - (len(vulnerable_regions) * 15.0)

        recommendations: list[str] = []
        if standby_count < active_count:
            recommendations.append("Add standby region to improve failover readiness")
        if rpo > 300:
            recommendations.append("Reduce RPO target with more frequent backups")
        if rto > 600:
            recommendations.append("Improve RTO with automated failover procedures")

        return {
            "timestamp": datetime.utcnow(),
            "region_states": region_states,
            "failover_readiness_percent": round(failover_readiness, 2),
            "disaster_recovery_rpo_seconds": rpo,
            "disaster_recovery_rto_seconds": rto,
            "backup_verification_status": backup_status,
            "resilience_score": round(max(0.0, min(100.0, resilience_score)), 2),
            "vulnerable_regions": vulnerable_regions,
            "redundancy_level": data.get("redundancy_level", "active-standby"),
            "active_active_capable": data.get("active_active_capable", False),
            "recommended_improvements": recommendations,
            "last_dr_test_date": data.get("last_dr_test_date", ""),
        }

    def to_schema(self, result: dict[str, Any]) -> RegionalResilienceOrchestration:
        """Convert an orchestration result dict to a RegionalResilienceOrchestration schema."""
        return RegionalResilienceOrchestration(**result)
