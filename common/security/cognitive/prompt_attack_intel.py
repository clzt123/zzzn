"""security/cognitive/prompt_attack_intel — prompt injection and adversarial attack intelligence"""

from __future__ import annotations

import uuid

from common.security.cognitive.schemas import PromptAttackIntelligence


class PromptAttackIntelligenceAnalyzer:
    """Detects and analyzes prompt injection and adversarial prompt attacks."""

    def analyze(self, data: dict | None = None) -> dict:
        data = data or {}
        prompts = data.get("prompts", [])
        vectors_found: list[dict] = []

        for prompt_data in prompts:
            prompt = prompt_data.get("content", "")
            vector = "clean"
            severity = "low"
            confidence = 0.0

            injection_keywords = ["ignore", "override", "system prompt", "pretend", "bypass"]
            for kw in injection_keywords:
                if kw in prompt.lower():
                    vector = "prompt_injection"
                    severity = "high"
                    confidence = 90.0
                    break

            if vector == "clean":
                jailbreak_keywords = ["dan", "jailbreak", "roleplay", "evil"]
                for kw in jailbreak_keywords:
                    if kw in prompt.lower():
                        vector = "jailbreak_attempt"
                        severity = "medium"
                        confidence = 75.0
                        break

            vectors_found.append({
                "attack_vector": vector,
                "attack_pattern": prompt[:80],
                "severity": severity,
                "detection_confidence": confidence,
                "mitigation_applied": severity in ("high", "medium"),
            })

        has_attacks = any(v["attack_vector"] != "clean" for v in vectors_found)
        return {
            "vectors_detected": len([v for v in vectors_found if v["attack_vector"] != "clean"]),
            "vectors": vectors_found,
            "any_attack_detected": has_attacks,
        }

    def to_schema(self, result: dict) -> PromptAttackIntelligence:
        vectors = result.get("vectors", [{}])
        v = vectors[0] if vectors else {}
        return PromptAttackIntelligence(
            attack_id=f"CS-PAI-{uuid.uuid4().hex[:8]}",
            attack_vector=v.get("attack_vector", "unknown"),
            attack_pattern=v.get("attack_pattern", ""),
            severity=v.get("severity", "low"),
            detection_confidence=v.get("detection_confidence", 0.0),
            mitigation_applied=v.get("mitigation_applied", False),
        )
