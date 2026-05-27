"""HumanSovereigntyReinforcementEngine — reinforces human sovereignty in AI-augmented decision environments."""
from __future__ import annotations

import hashlib

from civilization.human_symbiosis.schemas import PREFIX, HumanSovereigntyReinforcement


class HumanSovereigntyReinforcementEngine:
    """Engine for reinforcing human sovereignty through overrides, reversals, and sovereign gates."""

    def run(self, data: dict | None = None) -> dict:
        """Assess human sovereignty reinforcement from provided data.

        Args:
            data: dict with optional keys: sovereignty_domain, human_override_mechanisms,
                  override_success_rate, ai_decision_reversal_count, human_decision_primacy_index,
                  sovereign_gate_count, reinforcement_effectiveness

        Returns:
            dict with sovereignty reinforcement metrics
        """
        if data is None:
            data = {}

        sovereignty_domain = data.get("sovereignty_domain", "")
        human_override_mechanisms = list(data.get("human_override_mechanisms", []))
        ai_decision_reversal_count = max(0, int(data.get("ai_decision_reversal_count", 0)))
        sovereign_gate_count = max(0, int(data.get("sovereign_gate_count", 0)))

        override_success_rate = max(0.0, min(1.0, float(data.get("override_success_rate", 0.0))))
        human_decision_primacy_index = max(0.0, min(1.0, float(data.get("human_decision_primacy_index", 0.0))))
        reinforcement_effectiveness = max(0.0, min(1.0, float(data.get("reinforcement_effectiveness", 0.0))))

        # Deterministic hash from data content
        hash_content = (
            f"{sovereignty_domain}|"
            f"{'|'.join(sorted(human_override_mechanisms))}|"
            f"{override_success_rate:.4f}|{ai_decision_reversal_count}|"
            f"{human_decision_primacy_index:.4f}|{sovereign_gate_count}|"
            f"{reinforcement_effectiveness:.4f}"
        )
        sovereignty_hash = hashlib.sha256(hash_content.encode("utf-8")).hexdigest()

        return {
            "sovereignty_domain": sovereignty_domain,
            "human_override_mechanisms": human_override_mechanisms,
            "override_success_rate": round(override_success_rate, 4),
            "ai_decision_reversal_count": ai_decision_reversal_count,
            "human_decision_primacy_index": round(human_decision_primacy_index, 4),
            "sovereign_gate_count": sovereign_gate_count,
            "reinforcement_effectiveness": round(reinforcement_effectiveness, 4),
            "sovereignty_hash": sovereignty_hash,
        }

    def to_schema(self, result: dict) -> HumanSovereigntyReinforcement:
        """Convert result dict to HumanSovereigntyReinforcement schema."""
        return HumanSovereigntyReinforcement(
            sovereignty_domain=result.get("sovereignty_domain", ""),
            human_override_mechanisms=result.get("human_override_mechanisms", []),
            override_success_rate=result.get("override_success_rate", 0.0),
            ai_decision_reversal_count=result.get("ai_decision_reversal_count", 0),
            human_decision_primacy_index=result.get("human_decision_primacy_index", 0.0),
            sovereign_gate_count=result.get("sovereign_gate_count", 0),
            reinforcement_effectiveness=result.get("reinforcement_effectiveness", 0.0),
            sovereignty_hash=result.get("sovereignty_hash", ""),
        )
