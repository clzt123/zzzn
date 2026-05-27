"""executive/worldwide/incident_map — maps worldwide incidents across all regions"""

from __future__ import annotations

import uuid

from executive.worldwide.schemas import WorldwideIncidentMap


class WorldwideIncidentMapper:
    """Maps active incidents across all global regions."""

    def map_incidents(
        self,
        incidents_by_region: dict[str, int] | None = None,
        severity_breakdown: dict[str, int] | None = None,
    ) -> WorldwideIncidentMap:
        incidents_by_region = incidents_by_region or {}
        severity_breakdown = severity_breakdown or {}

        total_active = sum(incidents_by_region.values())

        # Find hottest region (most incidents)
        if incidents_by_region:
            hottest_region = max(incidents_by_region, key=lambda k: incidents_by_region[k])
        else:
            hottest_region = ""

        # Determine global severity
        critical_count = severity_breakdown.get("critical", 0)
        high_count = severity_breakdown.get("high", 0)
        medium_count = severity_breakdown.get("medium", 0)

        if critical_count > 0:
            global_severity = "critical"
        elif high_count > 0 or total_active > 10:
            global_severity = "high"
        elif medium_count > 0 or total_active > 5:
            global_severity = "medium"
        else:
            global_severity = "low"

        return WorldwideIncidentMap(
            map_id=f"incident-map-{uuid.uuid4().hex[:8]}",
            total_active_incidents=total_active,
            incidents_by_region=incidents_by_region,
            incidents_by_severity=severity_breakdown,
            hottest_region=hottest_region,
            global_severity=global_severity,
        )

    def is_region_hot(self, incident_map: WorldwideIncidentMap, region: str, threshold: int = 3) -> bool:
        return incident_map.incidents_by_region.get(region, 0) >= threshold
