"""cognitive/decision/decision_tree — strategic incident prioritization"""

from __future__ import annotations

import uuid

from cognitive.decision.schemas import CognitiveDecision


class StrategicIncidentPrioritizer:
    """Prioritizes incidents based on severity, impact, urgency, and blast radius."""

    def prioritize(self, incidents: list[dict] | None = None) -> list[dict]:
        incidents = incidents or []

        scored: list[dict] = []
        for inc in incidents:
            severity = inc.get("severity", "low")
            impact = inc.get("impact", 0)
            urgency = inc.get("urgency", 0)
            blast_radius = inc.get("blast_radius", 1)
            affected_regions = inc.get("affected_regions", 1)

            severity_weight = {"critical": 100, "high": 75, "medium": 50, "low": 25}.get(severity, 0)

            score = (
                severity_weight * 0.40
                + impact * 0.25
                + urgency * 0.20
                + blast_radius * 0.10
                + affected_regions * 0.05
            )

            scored.append({**inc, "priority_score": round(score, 2)})

        scored.sort(key=lambda x: x.get("priority_score", 0), reverse=True)
        return scored

    def top_incidents(self, incidents: list[dict], n: int = 5) -> list[dict]:
        return self.prioritize(incidents)[:n]

    def to_decision(self, incident: dict, rank: int) -> CognitiveDecision:
        decision_id = f"CD-DEC-{uuid.uuid4().hex[:8]}"
        return CognitiveDecision(
            decision_id=decision_id,
            decision_type="prioritization",
            decision_label=f"Priority {rank}: {incident.get('incident_id', 'unknown')}",
            inputs_summary=f"Severity={incident.get('severity')}, Impact={incident.get('impact')}",
            selected_option=str(incident.get("incident_id", "none")),
            confidence=incident.get("priority_score", 50.0),
            rationale=f"Ranked #{rank} with score {incident.get('priority_score', 0):.1f}",
            lineage_ref=f"{decision_id}-lineage",
        )
