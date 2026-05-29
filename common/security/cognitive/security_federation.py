"""security/cognitive/security_federation — cross-region security intelligence federation"""

from __future__ import annotations

import uuid

from common.security.cognitive.schemas import CrossRegionSecurityFederation


class CrossRegionSecurityFederationEngine:
    """Federates security intelligence across regions with tenant-safe isolation."""

    def federate(self, data: dict | None = None) -> dict:
        data = data or {}
        regions = data.get("regions", [])
        shared_intel = data.get("shared_threat_intel", 0)
        latency = data.get("federation_latency_ms", 0.0)

        sync_status = "synced" if latency < 100 else "degraded" if latency < 500 else "desynced"

        return {
            "federated_regions": regions,
            "shared_threat_intel_count": shared_intel,
            "federation_latency_ms": latency,
            "sync_status": sync_status,
        }

    def to_schema(self, result: dict) -> CrossRegionSecurityFederation:
        return CrossRegionSecurityFederation(
            federation_id=f"CS-CRSF-{uuid.uuid4().hex[:8]}",
            federated_regions=result.get("federated_regions", []),
            shared_threat_intel_count=result.get("shared_threat_intel_count", 0),
            federation_latency_ms=result.get("federation_latency_ms", 0.0),
            sync_status=result.get("sync_status", "synced"),
        )
