"""executive/sovereign_command/neural_intel_map.py — enterprise neural intelligence map builder"""

from __future__ import annotations

import uuid

from executive.sovereign_command.schemas import EnterpriseNeuralIntelligenceMap


class EnterpriseNeuralIntelligenceMapper:
    """Builds enterprise-wide neural intelligence map linking all cognitive domains."""

    def map(self, data: dict | None = None) -> dict:
        data = data or {}
        domains = data.get("domains", [])
        synapses = data.get("synapses", 0)
        flow_rate = data.get("intelligence_flow_rate", 0.0)
        cross_links = data.get("cross_domain_links", 0)

        health = min(100.0, (synapses * 5) + (flow_rate * 0.5) + (cross_links * 10))

        return {
            "connected_domains": domains,
            "active_synapses": synapses,
            "intelligence_flow_rate": flow_rate,
            "cross_domain_links": cross_links,
            "neural_map_health": round(health, 2),
        }

    def to_schema(self, result: dict) -> EnterpriseNeuralIntelligenceMap:
        return EnterpriseNeuralIntelligenceMap(
            map_id=f"ESC-ENI-{uuid.uuid4().hex[:8]}",
            connected_domains=result.get("connected_domains", []),
            active_synapses=result.get("active_synapses", 0),
            intelligence_flow_rate=result.get("intelligence_flow_rate", 0.0),
            cross_domain_links=result.get("cross_domain_links", 0),
            neural_map_health=result.get("neural_map_health", 100.0),
        )
