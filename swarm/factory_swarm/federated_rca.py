from __future__ import annotations

import hashlib
from typing import Any, Optional

from .schemas import FederatedRCAIntelligence


class FederatedRCAEngine:
    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        contributing_factories: list[str] = list(src.get("contributing_factories", []))
        root_cause_candidates: list[str] = list(src.get("root_cause_candidates", []))
        raw_conf = float(src.get("federated_confidence", 0.0))
        federated_confidence = max(0.0, min(1.0, raw_conf))

        # Compute rca_convergence based on contributing count vs total candidates
        contributing_count = len(contributing_factories)
        total_factories = max(1, int(src.get("total_factories", contributing_count)))
        rca_convergence = round(contributing_count / max(1, total_factories), 4)

        hash_input = "|".join([
            ",".join(sorted(contributing_factories)),
            ",".join(sorted(root_cause_candidates)),
            str(round(federated_confidence, 4)),
            str(round(rca_convergence, 4)),
        ])
        rca_hash = hashlib.sha256(hash_input.encode()).hexdigest()

        return {
            "contributing_factories": contributing_factories,
            "root_cause_candidates": root_cause_candidates,
            "federated_confidence": round(federated_confidence, 4),
            "rca_convergence": rca_convergence,
            "rca_hash": rca_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> FederatedRCAIntelligence:
        return FederatedRCAIntelligence(
            contributing_factories=result.get("contributing_factories", []),
            root_cause_candidates=result.get("root_cause_candidates", []),
            federated_confidence=result.get("federated_confidence", 0.0),
            rca_convergence=result.get("rca_convergence", 0.0),
            rca_hash=result.get("rca_hash", ""),
        )
