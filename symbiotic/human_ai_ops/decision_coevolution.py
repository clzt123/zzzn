from __future__ import annotations

import hashlib
from typing import Optional

from symbiotic.human_ai_ops.schemas import HumanAIDecisionCoevolution


__version__: str = "1.0.0"


class HumanAIDecisionCoevolutionTracker:
    """Tracks co-evolution of human and AI decision-making accuracy over time."""

    def run(self, data: Optional[dict] = None) -> dict:
        if data is None:
            data = {}

        decision_domain = str(data.get("decision_domain", ""))
        human_accuracy = round(float(data.get("human_accuracy", 0.0)), 4)
        ai_accuracy = round(float(data.get("ai_accuracy", 0.0)), 4)
        joint_accuracy = round(float(data.get("joint_accuracy", 0.0)), 4)

        # Clamp
        human_accuracy = max(0.0, min(1.0, human_accuracy))
        ai_accuracy = max(0.0, min(1.0, ai_accuracy))
        joint_accuracy = max(0.0, min(1.0, joint_accuracy))

        # synergy_gain = joint_accuracy - max(human, ai)
        synergy_gain = round(joint_accuracy - max(human_accuracy, ai_accuracy), 4)
        synergy_gain = max(-1.0, min(1.0, synergy_gain))

        hash_input = f"{decision_domain}|{human_accuracy:.4f}|{ai_accuracy:.4f}|{joint_accuracy:.4f}"
        coevolution_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        return {
            "decision_domain": decision_domain,
            "human_accuracy": human_accuracy,
            "ai_accuracy": ai_accuracy,
            "joint_accuracy": joint_accuracy,
            "synergy_gain": synergy_gain,
            "coevolution_hash": coevolution_hash,
        }

    def to_schema(self, result: dict) -> HumanAIDecisionCoevolution:
        return HumanAIDecisionCoevolution(
            decision_domain=result["decision_domain"],
            human_accuracy=result["human_accuracy"],
            ai_accuracy=result["ai_accuracy"],
            joint_accuracy=result["joint_accuracy"],
            synergy_gain=result["synergy_gain"],
            coevolution_hash=result["coevolution_hash"],
        )
