"""SocietalCollapseEarlyWarningSystem — monitors indicators for early collapse warnings."""
from __future__ import annotations

import hashlib

from civilization.resilience.schemas import PREFIX, SocietalCollapseEarlyWarning


class SocietalCollapseEarlyWarningSystem:
    """Monitors indicators and provides early warnings for societal collapse risks."""

    def run(self, data: dict | None = None) -> dict:
        """Generate early warning from provided data.

        Args:
            data: dict with optional keys: monitored_indicators, warning_level,
                  composite_risk_score, leading_indicator_values,
                  false_positive_rate, time_to_critical_horizon_months,
                  recommended_actions

        Returns:
            dict with early warning results
        """
        if data is None:
            data = {}

        monitored_indicators = data.get("monitored_indicators", [])
        warning_level = data.get("warning_level", "GREEN")
        leading_indicator_values = data.get("leading_indicator_values", {})
        time_to_critical_horizon_months = data.get("time_to_critical_horizon_months", 0)
        recommended_actions = data.get("recommended_actions", [])

        composite_risk_score = data.get("composite_risk_score", 0.0)
        false_positive_rate = data.get("false_positive_rate", 0.0)

        # Clamp to [0, 1]
        composite_risk_score = max(0.0, min(1.0, float(composite_risk_score)))
        false_positive_rate = max(0.0, min(1.0, float(false_positive_rate)))

        # Deterministic hash from data content only
        indicator_str = "|".join(
            f"{k}={v:.4f}" for k, v in sorted(leading_indicator_values.items())
        )
        hash_content = (
            f"{'|'.join(sorted(monitored_indicators))}|"
            f"{warning_level}|{composite_risk_score:.4f}|"
            f"{indicator_str}|{false_positive_rate:.4f}|"
            f"{time_to_critical_horizon_months}|"
            f"{'|'.join(sorted(recommended_actions))}"
        )
        warning_hash = hashlib.sha256(hash_content.encode("utf-8")).hexdigest()

        return {
            "monitored_indicators": monitored_indicators,
            "warning_level": warning_level,
            "composite_risk_score": composite_risk_score,
            "leading_indicator_values": leading_indicator_values,
            "false_positive_rate": false_positive_rate,
            "time_to_critical_horizon_months": time_to_critical_horizon_months,
            "recommended_actions": recommended_actions,
            "warning_hash": warning_hash,
        }

    def to_schema(self, result: dict) -> SocietalCollapseEarlyWarning:
        """Convert result dict to SocietalCollapseEarlyWarning schema."""
        return SocietalCollapseEarlyWarning(
            monitored_indicators=result.get("monitored_indicators", []),
            warning_level=result.get("warning_level", "GREEN"),
            composite_risk_score=result.get("composite_risk_score", 0.0),
            leading_indicator_values=result.get("leading_indicator_values", {}),
            false_positive_rate=result.get("false_positive_rate", 0.0),
            time_to_critical_horizon_months=result.get("time_to_critical_horizon_months", 0),
            recommended_actions=result.get("recommended_actions", []),
            warning_hash=result.get("warning_hash", ""),
        )
