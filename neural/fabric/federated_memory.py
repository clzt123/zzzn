"""neural/fabric/federated_memory — federated intelligence memory engine"""

from __future__ import annotations

import uuid
from datetime import datetime

from neural.fabric.schemas import FederatedIntelligenceMemory


class FederatedIntelligenceMemoryEngine:
    """Stores and retrieves federated intelligence across regions with tenant isolation."""

    def store(self, data: dict | None = None) -> dict:
        payload = data or {}
        regions = payload.get("regions", [])

        region_health = payload.get("region_health", {})
        for region in regions:
            if region not in region_health:
                region_health[region] = "healthy"

        healthy_count = sum(
            1 for v in region_health.values() if v == "healthy"
        )
        total_regions = len(regions) if regions else len(region_health)

        if total_regions == 0:
            fed_status = "disconnected"
        elif healthy_count == total_regions:
            fed_status = "connected"
        else:
            fed_status = "partial"

        shared = payload.get("shared_intelligence", [])
        isolated = payload.get("isolated_tenants", [])
        tenant_count = payload.get("tenant_count", len(isolated))

        return {
            "regions": regions,
            "tenant_count": tenant_count,
            "isolated_tenants": isolated,
            "shared_intelligence": shared,
            "region_health": region_health,
            "federation_status": fed_status,
            "total_memory_entries": len(shared) + tenant_count,
            "last_sync_at": datetime.utcnow(),
        }

    def to_schema(self, result: dict) -> FederatedIntelligenceMemory:
        return FederatedIntelligenceMemory(
            id=result.get("id", uuid.uuid4().hex),
            memory_name=result.get("memory_name", "federated-intelligence-memory"),
            regions=result.get("regions", []),
            tenant_count=result.get("tenant_count", 0),
            isolated_tenants=result.get("isolated_tenants", []),
            shared_intelligence=result.get("shared_intelligence", []),
            region_health=result.get("region_health", {}),
            federation_status=result.get("federation_status", "connected"),
            total_memory_entries=result.get("total_memory_entries", 0),
            last_sync_at=result.get("last_sync_at", datetime.utcnow()),
        )
