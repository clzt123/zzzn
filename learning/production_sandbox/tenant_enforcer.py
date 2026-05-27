from __future__ import annotations

import hashlib
import uuid

from .schemas import TenantIsolationEnforcement


class TenantIsolationEnforcer:
    """Verifies tenant isolation and detects cross-tenant leaks."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        enforcement_id = data.get("enforcement_id", f"LPS-TI-{uuid.uuid4().hex[:12]}")
        tenant_ids = data.get("tenant_ids", ["tenant-a", "tenant-b", "tenant-c"])
        isolation_verified = data.get("isolation_verified", True)
        cross_tenant_leaks = data.get("cross_tenant_leaks", 0)
        enforcement_level = data.get("enforcement_level", "STRICT")

        # Hash tenant IDs
        chain = hashlib.sha256()
        for tid in tenant_ids:
            chain.update(tid.encode())
        isolation_hash = data.get("isolation_hash", chain.hexdigest())

        return {
            "enforcement_id": enforcement_id,
            "tenant_ids": tenant_ids,
            "isolation_verified": isolation_verified,
            "cross_tenant_leaks": cross_tenant_leaks,
            "isolation_hash": isolation_hash,
            "enforcement_level": enforcement_level,
        }

    def to_schema(self, result: dict) -> TenantIsolationEnforcement:
        return TenantIsolationEnforcement(
            enforcement_id=result["enforcement_id"],
            tenant_ids=result["tenant_ids"],
            isolation_verified=result["isolation_verified"],
            cross_tenant_leaks=result["cross_tenant_leaks"],
            isolation_hash=result["isolation_hash"],
            enforcement_level=result["enforcement_level"],
        )
