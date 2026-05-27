"""pilot — Phase 12: Real-World Factory Pilot Integration.

Governance Rules (Mandatory):
    1. All production data connections MUST be shadow-mode first before direct MES coupling.
    2. All operator trust metrics MUST be transparent, auditable, and independently verifiable.
    3. All MTTR/scrap/hallucination/false-positive tracking MUST have before/after evidence.
    4. All MES data ingestion MUST be tenant-isolated and content-addressed via SHA-256.
    5. All pilot metrics MUST be Grafana-exportable with gauge panels.
    6. All pilot decisions MUST retain rollback capability and human-override gate.
"""

from __future__ import annotations

__version__: str = "1.0.0"
