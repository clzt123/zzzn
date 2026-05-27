"""governance/mesh/validation — regional governance validation"""

from __future__ import annotations

import uuid
from datetime import datetime

from governance.mesh.schemas import RegionalGovernanceValidation


class RegionalGovernanceValidator:
    """Validates policy compliance in a specific region."""

    def __init__(self) -> None:
        self._validations: dict[str, RegionalGovernanceValidation] = {}

    def validate(
        self,
        region_id: str,
        policy_id: str,
        compliance_data: dict | None = None,
    ) -> RegionalGovernanceValidation:
        """Validate policy compliance in a region.

        Score-based determination:
        - No violations -> compliant
        - Some violations (1-3) -> partial
        - Many violations (4+) -> non_compliant
        """
        compliance_data = compliance_data or {}

        violations: list[str] = compliance_data.get("violations", [])
        exempt = compliance_data.get("exempt", False)

        if exempt:
            status = "exempt"
        elif len(violations) == 0:
            status = "compliant"
        elif len(violations) <= 3:
            status = "partial"
        else:
            status = "non_compliant"

        validation = RegionalGovernanceValidation(
            validation_id=f"GV-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}",
            policy_id=policy_id,
            region_id=region_id,
            compliance_status=status,
            violations=violations,
        )
        self._validations[validation.validation_id] = validation
        return validation

    def get_validation(self, validation_id: str) -> RegionalGovernanceValidation | None:
        """Retrieve a validation by its ID."""
        return self._validations.get(validation_id)
