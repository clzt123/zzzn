"""security/cognitive/intrusion_simulator — cognitive intrusion simulation for proactive threat assessment"""

from __future__ import annotations

import hashlib
import uuid

from common.security.cognitive.schemas import CognitiveIntrusionSimulation


class CognitiveIntrusionSimulatorEngine:
    """Simulates cognitive intrusions to proactively identify security gaps."""

    def simulate(self, data: dict | None = None) -> dict:
        data = data or {}
        scenarios = data.get("scenarios", [])
        layered_defenses = data.get("layered_defenses", [])

        results: list[dict] = []
        for scenario in scenarios:
            layers = scenario.get("target_layers", ["model", "data"])
            defenses_per_layer = len(layered_defenses)

            success_prob = max(5.0, 80.0 - defenses_per_layer * 15.0)
            gaps = []
            if defenses_per_layer < 2:
                gaps.append("insufficient_layer_defense")
            if "model" in layers and "prompt_filter" not in layered_defenses:
                gaps.append("missing_prompt_filter")

            replay_data = f"{scenario.get('name', '')}:{','.join(layers)}:{defenses_per_layer}"
            replay_hash = hashlib.sha256(replay_data.encode()).hexdigest()

            results.append({
                "attack_scenario": scenario.get("name", "unnamed"),
                "simulated_layers": layers,
                "success_probability": success_prob,
                "detected_gaps": gaps,
                "recommended_hardening": [f"add_{gap}" for gap in gaps],
                "replay_hash": replay_hash,
            })

        return {
            "scenarios_simulated": len(results),
            "results": results,
        }

    def to_schema(self, result: dict) -> CognitiveIntrusionSimulation:
        results = result.get("results", [{}])
        r = results[0] if results else {}
        return CognitiveIntrusionSimulation(
            simulation_id=f"CS-CIS-{uuid.uuid4().hex[:8]}",
            attack_scenario=r.get("attack_scenario", ""),
            simulated_layers=r.get("simulated_layers", []),
            success_probability=r.get("success_probability", 0.0),
            detected_gaps=r.get("detected_gaps", []),
            recommended_hardening=r.get("recommended_hardening", []),
            replay_hash=r.get("replay_hash", ""),
        )
