"""neural/fabric/strategic_linker — strategic intelligence linker"""

from __future__ import annotations

import uuid
from datetime import datetime

from neural.fabric.schemas import StrategicIntelligenceLink


class StrategicIntelligenceLinker:
    """Links strategic intelligence across business units."""

    def link(self, data: dict | None = None) -> dict:
        payload = data or {}
        business_units = payload.get("business_units", [])
        strategic_mappings = payload.get("strategic_mappings", [])
        cross_bu_intelligence = payload.get("cross_bu_intelligence", [])

        link_count = len(strategic_mappings) + len(cross_bu_intelligence)
        bu_count = len(business_units)

        if bu_count == 0:
            alignment_score = 0.0
            linkage_status = "disconnected"
        elif link_count == 0:
            alignment_score = 0.0
            linkage_status = "disconnected"
        elif link_count < bu_count:
            alignment_score = round((link_count / bu_count) * 100.0, 2)
            linkage_status = "misaligned"
        else:
            alignment_score = 100.0
            linkage_status = "aligned"

        return {
            "business_units": business_units,
            "link_count": link_count,
            "strategic_mappings": strategic_mappings,
            "cross_bu_intelligence": cross_bu_intelligence,
            "alignment_score": alignment_score,
            "linkage_status": linkage_status,
            "last_linked_at": datetime.utcnow(),
        }

    def to_schema(self, result: dict) -> StrategicIntelligenceLink:
        return StrategicIntelligenceLink(
            id=result.get("id", uuid.uuid4().hex),
            link_name=result.get("link_name", "strategic-intelligence-link"),
            business_units=result.get("business_units", []),
            link_count=result.get("link_count", 0),
            strategic_mappings=result.get("strategic_mappings", []),
            cross_bu_intelligence=result.get("cross_bu_intelligence", []),
            alignment_score=result.get("alignment_score", 0.0),
            linkage_status=result.get("linkage_status", "aligned"),
            last_linked_at=result.get("last_linked_at", datetime.utcnow()),
        )
