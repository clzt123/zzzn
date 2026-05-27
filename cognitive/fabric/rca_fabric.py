"""cognitive/fabric/rca_fabric — RCA intelligence fabric for root cause analysis intelligence"""

from __future__ import annotations

import uuid

from cognitive.fabric.schemas import RCAIntelligence


class RCAIntelligenceFabric:
    """Analyzes Root Cause Analysis data for cross-domain intelligence."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}

        active_investigations = data.get("active_investigations", 0)
        root_causes = data.get("root_causes_identified", 0)
        mttd = data.get("mean_time_to_detect_min", 30.0)
        patterns = data.get("recurring_patterns", [])
        links = data.get("cross_domain_links", {})

        return {
            "active_investigations": active_investigations,
            "root_causes_identified": root_causes,
            "mean_time_to_detect_min": mttd,
            "recurring_patterns": patterns,
            "cross_domain_links": links,
        }

    def to_schema(self, result: dict) -> RCAIntelligence:
        return RCAIntelligence(
            intelligence_id=f"CF-RCA-{uuid.uuid4().hex[:8]}",
            active_investigations=result["active_investigations"],
            root_causes_identified=result["root_causes_identified"],
            mean_time_to_detect_min=result["mean_time_to_detect_min"],
            recurring_patterns=result["recurring_patterns"],
            cross_domain_links=result["cross_domain_links"],
        )
