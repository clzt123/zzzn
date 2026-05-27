"""federation/knowledge/policy_filter — policy-gated knowledge exchange"""

from __future__ import annotations

import uuid

from federation.knowledge.schemas import FederatedInsight, PolicyFilteredExchange


class PolicyFilteredExchangeManager:
    """Gates cross-region knowledge exchange through policy rules."""

    def __init__(self) -> None:
        self._policies: dict[str, dict] = {}

    def add_policy(self, policy_name: str, rules: dict) -> None:
        self._policies[policy_name] = rules

    def remove_policy(self, policy_name: str) -> None:
        self._policies.pop(policy_name, None)

    def list_policies(self) -> list[str]:
        return list(self._policies.keys())

    def exchange(
        self,
        source_region: str,
        target_region: str,
        insights: list[FederatedInsight],
    ) -> PolicyFilteredExchange:
        applied_rules: list[str] = []
        audit_trail: list[str] = []
        filtered_insights: list[str] = []
        denied = False
        denial_reason = ""

        for policy_name, rules in self._policies.items():
            if not self._policy_applies(policy_name, source_region, target_region, rules):
                continue
            applied_rules.append(policy_name)

            if self._target_blocked(target_region, rules):
                denied = True
                denial_reason = f"Target region '{target_region}' blocked by policy '{policy_name}'"
                audit_trail.append(f"DENY:{policy_name}:target:{denial_reason}")
                continue

            for insight in insights:
                if self._insight_passes(insight, rules):
                    filtered_insights.append(insight.insight_id)
                    audit_trail.append(f"ALLOW:{policy_name}:{insight.insight_id}")
                else:
                    denied = True
                    denial_reason = f"Blocked by policy '{policy_name}' for insight {insight.insight_id}"
                    audit_trail.append(f"DENY:{policy_name}:{insight.insight_id}:{denial_reason}")

        if not self._policies:
            filtered_insights = [i.insight_id for i in insights]
            audit_trail = [f"ALLOW:no_policy:{i.insight_id}" for i in insights]

        return PolicyFilteredExchange(
            exchange_id=f"pfe-{uuid.uuid4().hex[:8]}",
            source_region=source_region,
            target_region=target_region,
            insight_ids=filtered_insights,
            policy_rules_applied=applied_rules,
            allowed=not denied,
            denial_reason=denial_reason,
            audit_trail=audit_trail,
        )

    def _policy_applies(
        self,
        policy_name: str,
        source: str,
        target: str,
        rules: dict,
    ) -> bool:
        allowed_regions = rules.get("regions", [])
        if allowed_regions and source not in allowed_regions:
            return False
        return True

    def _target_blocked(self, target: str, rules: dict) -> bool:
        blocked_regions = rules.get("blocked_regions", [])
        return target in blocked_regions

    def _insight_passes(self, insight: FederatedInsight, rules: dict) -> bool:
        min_confidence = rules.get("min_confidence")
        if min_confidence is not None and insight.confidence < min_confidence:
            return False
        allowed_types = rules.get("insight_types", [])
        if allowed_types and insight.insight_type not in allowed_types:
            return False
        blocked_tenants = rules.get("blocked_tenants", [])
        for tid in insight.tenant_ids:
            if tid in blocked_tenants:
                return False
        return True
