"""evaluation/drift/tool_selection — tool call distribution shift analysis using Jensen-Shannon divergence"""

from __future__ import annotations

import math

from evaluation.drift.schemas import ToolSelectionDrift


class ToolSelectionDriftDetector:
    """Detects shifts in tool selection patterns using JS divergence approximation."""

    def __init__(self, threshold: float = 0.2):
        self.threshold = threshold

    @staticmethod
    def _kl_divergence(p: dict[str, float], q: dict[str, float]) -> float:
        """Compute Kullback-Leibler divergence: KL(P || Q)."""
        all_keys = set(p.keys()) | set(q.keys())
        kl = 0.0
        for k in all_keys:
            pk = p.get(k, 1e-10)
            qk = q.get(k, 1e-10)
            if pk > 0 and qk > 0:
                kl += pk * math.log(pk / qk)
        return kl

    @classmethod
    def js_divergence(cls, p: dict[str, float], q: dict[str, float]) -> float:
        """Compute Jensen-Shannon divergence between two distributions."""
        all_keys = set(p.keys()) | set(q.keys())
        m: dict[str, float] = {}
        for k in all_keys:
            m[k] = (p.get(k, 0.0) + q.get(k, 0.0)) / 2.0
        return (cls._kl_divergence(p, m) + cls._kl_divergence(q, m)) / 2.0

    @staticmethod
    def _normalize(distribution: dict[str, float]) -> dict[str, float]:
        total = sum(distribution.values())
        if total == 0:
            return distribution
        return {k: v / total for k, v in distribution.items()}

    def detect(
        self,
        historical_distribution: dict[str, float],
        current_distribution: dict[str, float],
    ) -> ToolSelectionDrift:
        """Detect tool selection drift between historical and current distributions."""
        hist_norm = self._normalize(historical_distribution)
        curr_norm = self._normalize(current_distribution)

        js = self.js_divergence(hist_norm, curr_norm)

        hist_tools = set(hist_norm.keys())
        curr_tools = set(curr_norm.keys())
        added = list(curr_tools - hist_tools)
        removed = list(hist_tools - curr_tools)

        # Distribution shift per tool
        shift: dict[str, float] = {}
        all_tools = hist_tools | curr_tools
        for tool in all_tools:
            delta = abs(curr_norm.get(tool, 0.0) - hist_norm.get(tool, 0.0))
            if delta > 0.01:
                shift[tool] = round(delta, 4)

        drift_detected = js > self.threshold or len(added) > 0 or len(removed) > 0

        return ToolSelectionDrift(
            js_divergence=round(js, 4),
            added_tools=added,
            removed_tools=removed,
            distribution_shift=shift,
            drift_detected=drift_detected,
            threshold=self.threshold,
        )
