from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any

from cognition.continuum_fabric.schemas import SemanticCivilizationInheritance


__version__: str = "1.0.0"

PREFIX = "CCF"


class SemanticCivilizationInheritancePropagator:
    """Propagates semantic inheritance across civilizations with SHA-256 lineage."""

    def __init__(self, data: dict[str, Any] | None = None) -> None:
        self._data: dict[str, Any] = data or {}

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def process(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Propagate semantic inheritance and compute fidelity via SHA-256 lineage hash."""
        payload = data if data is not None else self._data

        source_civilization = str(payload.get("source_civilization") or "unknown")
        inherited_semantics = list(payload.get("inherited_semantics") or payload.get("semantics") or [])
        if not inherited_semantics:
            inherited_semantics = ["default-semantic-0"]

        raw = source_civilization + "::".join(inherited_semantics) + datetime.utcnow().isoformat()
        lineage_digest = hashlib.sha256(raw.encode("utf-8")).hexdigest()
        inheritance_fidelity = (int(lineage_digest[-4:], 16) % 1000) / 1000.0

        semantic_drift = float(payload.get("semantic_drift", 0.0) or 0.0)

        return {
            "inheritance_id": f"{PREFIX}-SCI-{uuid.uuid4().hex[:8]}",
            "source_civilization": source_civilization,
            "inherited_semantics": inherited_semantics,
            "inheritance_fidelity": round(inheritance_fidelity, 6),
            "semantic_drift": round(semantic_drift, 6),
        }

    def to_schema(self, result: dict[str, Any]) -> SemanticCivilizationInheritance:
        """Convert a process result dict into a validated schema instance."""
        return SemanticCivilizationInheritance(**result)
