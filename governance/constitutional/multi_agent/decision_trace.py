"""CollectiveDecisionTraceRecorder — records and traces collective decision-making processes."""
from __future__ import annotations

import hashlib
from typing import Any

from governance.constitutional.multi_agent.schemas import CollectiveDecisionTrace


class CollectiveDecisionTraceRecorder:
    """Records collective decision traces with vote tracking and rationale documentation."""

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Run decision trace recording on the provided data.

        Parameters
        ----------
        data : dict | None
            Expected keys: trace_id, decision_topic, voting_agents, votes_for,
            votes_against, abstentions, decision_rationale, decision_timestamp,
            trace_hash

        Returns
        -------
        dict[str, Any]
        """
        if data is None:
            return {
                "trace_id": "",
                "decision_topic": "",
                "voting_agents": [],
                "votes_for": 0,
                "votes_against": 0,
                "abstentions": 0,
                "decision_rationale": "",
                "decision_timestamp": "",
                "trace_hash": "",
            }

        decision_topic: str = str(data.get("decision_topic", ""))
        voting_agents: list[str] = list(data.get("voting_agents", []))
        votes_for: int = int(data.get("votes_for", 0))
        votes_against: int = int(data.get("votes_against", 0))
        abstentions: int = int(data.get("abstentions", 0))
        decision_rationale: str = str(data.get("decision_rationale", ""))
        decision_timestamp: str = str(data.get("decision_timestamp", ""))

        # Generate deterministic hash from data content
        content = (
            decision_topic
            + ",".join(sorted(voting_agents))
            + str(votes_for)
            + str(votes_against)
            + str(abstentions)
            + decision_rationale
            + decision_timestamp
        )
        trace_hash: str = hashlib.sha256(content.encode("utf-8")).hexdigest()

        return {
            "trace_id": data.get("trace_id", ""),
            "decision_topic": decision_topic,
            "voting_agents": voting_agents,
            "votes_for": votes_for,
            "votes_against": votes_against,
            "abstentions": abstentions,
            "decision_rationale": decision_rationale,
            "decision_timestamp": decision_timestamp,
            "trace_hash": trace_hash,
        }

    def to_schema(self, result: dict[str, Any]) -> CollectiveDecisionTrace:
        """Convert a result dict into a CollectiveDecisionTrace model."""
        return CollectiveDecisionTrace(**result)
