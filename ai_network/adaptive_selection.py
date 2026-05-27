"""ai_network/adaptive_selection — workload-aware adaptive model selection"""

from __future__ import annotations

import uuid

from ai_network.schemas import AdaptiveModelSelection


class AdaptiveModelSelector:
    """Selects the best model based on workload characteristics."""

    def __init__(self) -> None:
        self._capability_map: dict[str, dict[str, float]] = {}

    def register_model_capability(
        self, model: str, vendor: str, capabilities: dict[str, float]
    ) -> None:
        key = f"{vendor}:{model}"
        self._capability_map[key] = capabilities

    def select(
        self,
        workload_type: str,
        available_models: list[dict] | None = None,
    ) -> AdaptiveModelSelection:
        best_model = ""
        best_vendor = ""
        best_score = -1.0
        alternatives: list[str] = []

        candidates = available_models or [
            {"model": k.split(":")[1], "vendor": k.split(":")[0]}
            for k in self._capability_map
        ]

        for c in candidates:
            key = f"{c['vendor']}:{c['model']}"
            caps = self._capability_map.get(key, {})
            score = caps.get(workload_type, 0.5)
            if score > best_score:
                if best_model:
                    alternatives.append(f"{best_vendor}:{best_model}")
                best_score = score
                best_model = c["model"]
                best_vendor = c["vendor"]
            else:
                alternatives.append(f"{c['vendor']}:{c['model']}")

        reasons: dict[str, str] = {
            "chat": "Optimized for conversational tasks",
            "code_gen": "Optimized for code generation",
            "analysis": "Optimized for analytical reasoning",
            "summary": "Optimized for summarization",
            "translation": "Optimized for translation tasks",
        }

        return AdaptiveModelSelection(
            selection_id=f"ams-{uuid.uuid4().hex[:8]}",
            workload_type=workload_type,
            selected_model=best_model,
            selected_vendor=best_vendor,
            confidence=round(best_score, 4) if best_score >= 0 else 0.0,
            reasoning=reasons.get(workload_type, "General purpose selection"),
            alternatives=alternatives[:3],
        )
