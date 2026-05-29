"""governance/human_oversight/human_in_loop_gate — enterprise governance human-in-the-loop gate engine"""

from __future__ import annotations

import hashlib
import uuid
from datetime import datetime

from governance.human_oversight.schemas import EnterpriseGovernanceHumanInLoopGate

PREFIX = "GHO"


class EnterpriseGovernanceHumanInLoopGateEngine:
    """Engine for enterprise governance human-in-the-loop gate decisions."""

    def run(self, data: dict | None = None) -> dict:
        data = data or {}
        passed = data.get("gate_checks_passed", 8)
        failed = data.get("gate_checks_failed", 1)
        override_required = data.get("human_override_required", True)
        decisions = data.get("gate_decisions", ["approved", "escalated", "rejected"])

        raw = f"{PREFIX}-SH-{passed}-{failed}-{override_required}"
        enterprise_governance_hash = hashlib.sha256(raw.encode()).hexdigest()

        gate_id = f"{PREFIX}-SH-{uuid.uuid4().hex[:8]}"

        return {
            "gate_id": gate_id,
            "gate_checks_passed": passed,
            "gate_checks_failed": failed,
            "human_override_required": override_required,
            "gate_decisions": decisions,
            "enterprise_governance_hash": enterprise_governance_hash,
        }

    def to_schema(self, result: dict) -> EnterpriseGovernanceHumanInLoopGate:
        return EnterpriseGovernanceHumanInLoopGate(
            gate_id=result["gate_id"],
            gate_checks_passed=result["gate_checks_passed"],
            gate_checks_failed=result["gate_checks_failed"],
            human_override_required=result["human_override_required"],
            gate_decisions=result["gate_decisions"],
            enterprise_governance_hash=result["enterprise_governance_hash"],
        )
