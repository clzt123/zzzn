from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any

from .schemas import CausalLinkageTrace


class CausalLinkageTracer:
    """Traces causal linkage chains for the truth loop."""

    def __init__(self) -> None:
        self._causal_links: int = 0
        self._verified_links: int = 0
        self._linkage_strength: float = 0.0
        self._trace_hash_chain: str = ""
        self._linkage_lineage: list[str] = []

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}
        self._causal_links = data.get("causal_links", 0)
        self._verified_links = data.get("verified_links", 0)
        self._linkage_lineage = list(data.get("linkage_lineage", []))

        if self._causal_links > 0:
            self._linkage_strength = self._verified_links / self._causal_links
        else:
            self._linkage_strength = data.get("linkage_strength", 0.0)

        raw = f"{self._causal_links}:{self._verified_links}:{self._linkage_strength}:{';'.join(self._linkage_lineage)}"
        self._trace_hash_chain = hashlib.sha256(raw.encode()).hexdigest()

        return {
            "causal_links": self._causal_links,
            "verified_links": self._verified_links,
            "linkage_strength": self._linkage_strength,
            "trace_hash_chain": self._trace_hash_chain,
            "linkage_lineage": list(self._linkage_lineage),
        }

    def to_schema(self, result: dict[str, Any]) -> CausalLinkageTrace:
        return CausalLinkageTrace(
            causal_links=result.get("causal_links", 0),
            verified_links=result.get("verified_links", 0),
            linkage_strength=result.get("linkage_strength", 0.0),
            trace_hash_chain=result.get("trace_hash_chain", ""),
            linkage_lineage=list(result.get("linkage_lineage", [])),
        )
