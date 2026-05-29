"""AgentNegotiationProtocolEngine — mediates negotiation between agents with constitutional oversight."""
from __future__ import annotations

import hashlib
from typing import Any

from governance.constitutional.multi_agent.schemas import AgentNegotiationProtocol


class AgentNegotiationProtocolEngine:
    """Negotiation engine for bilateral agent interactions under constitutional constraints."""

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Run negotiation analysis on the provided data.

        Parameters
        ----------
        data : dict | None
            Expected keys: negotiation_id, initiating_agent, target_agent,
            proposal_summary, counter_proposals, accepted, negotiation_rounds,
            compromise_score, negotiation_hash

        Returns
        -------
        dict[str, Any]
        """
        if data is None:
            return {
                "negotiation_id": "",
                "initiating_agent": "",
                "target_agent": "",
                "proposal_summary": "",
                "counter_proposals": [],
                "accepted": False,
                "negotiation_rounds": 0,
                "compromise_score": 0.0,
                "negotiation_hash": "",
            }

        initiating_agent: str = str(data.get("initiating_agent", ""))
        target_agent: str = str(data.get("target_agent", ""))
        proposal_summary: str = str(data.get("proposal_summary", ""))
        counter_proposals: list[str] = list(data.get("counter_proposals", []))
        accepted: bool = bool(data.get("accepted", False))
        negotiation_rounds: int = int(data.get("negotiation_rounds", 0))
        compromise_score: float = round(max(0.0, min(1.0, float(data.get("compromise_score", 0.0)))), 4)

        # Auto-accept if compromise score reaches threshold
        if not accepted and compromise_score >= 0.8:
            accepted = True

        # Generate deterministic hash from data content
        content = (
            initiating_agent
            + target_agent
            + proposal_summary
            + ",".join(counter_proposals)
            + str(accepted)
            + str(negotiation_rounds)
            + str(compromise_score)
        )
        negotiation_hash: str = hashlib.sha256(content.encode("utf-8")).hexdigest()

        return {
            "negotiation_id": data.get("negotiation_id", ""),
            "initiating_agent": initiating_agent,
            "target_agent": target_agent,
            "proposal_summary": proposal_summary,
            "counter_proposals": counter_proposals,
            "accepted": accepted,
            "negotiation_rounds": negotiation_rounds,
            "compromise_score": compromise_score,
            "negotiation_hash": negotiation_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> AgentNegotiationProtocol:
        """Convert a result dict into an AgentNegotiationProtocol model."""
        return AgentNegotiationProtocol(**result)
