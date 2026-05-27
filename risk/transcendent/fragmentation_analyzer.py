"""risk/transcendent/fragmentation_analyzer — supra-intelligence fragmentation analysis"""

from __future__ import annotations

import hashlib
import uuid
from typing import Any

from risk.transcendent.schemas import SupraIntelligenceFragmentation

PREFIX = "RTX"


class SupraIntelligenceFragmentationAnalyzer:
    """Analyzes supra-intelligence fragmentation across domains."""

    def analyze(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        data = data or {}

        domains_input = data.get("domains", [])
        base_severity = float(data.get("base_severity", 0.0))

        fragmented_domains: list[str] = []
        if isinstance(domains_input, list):
            fragmented_domains = [str(d) for d in domains_input if d]

        # Fragmentation severity via SHA-256 domain signatures
        domain_hashes: list[int] = []
        for domain in fragmented_domains:
            h = hashlib.sha256(domain.encode()).hexdigest()
            domain_hashes.append(int(h[:8], 16) % 100)

        avg_domain_hash = sum(domain_hashes) / max(1, len(domain_hashes)) if domain_hashes else 0
        fragmentation_severity = round(min(100.0, max(0.0, base_severity + avg_domain_hash * 0.3 + len(fragmented_domains) * 3.0)), 2)

        # Reintegration possible when severity is below threshold
        reintegration_possible = fragmentation_severity < 70.0 and len(fragmented_domains) < 15

        # Fragmentation signature: compound hash of all domains
        if fragmented_domains:
            sig_input = "::".join(sorted(fragmented_domains))
            fragmentation_signature = hashlib.sha256(sig_input.encode()).hexdigest()[:16]
        else:
            fragmentation_signature = "none"

        return {
            "fragmented_domains": fragmented_domains,
            "fragmentation_severity": fragmentation_severity,
            "reintegration_possible": reintegration_possible,
            "fragmentation_signature": fragmentation_signature,
        }

    def to_schema(self, result: dict[str, Any]) -> SupraIntelligenceFragmentation:
        return SupraIntelligenceFragmentation(
            fragmentation_id=f"{PREFIX}-FRG-{uuid.uuid4().hex[:8]}",
            fragmented_domains=result["fragmented_domains"],
            fragmentation_severity=result["fragmentation_severity"],
            reintegration_possible=result["reintegration_possible"],
            fragmentation_signature=result["fragmentation_signature"],
        )
