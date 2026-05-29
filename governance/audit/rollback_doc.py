"""governance/audit/rollback_doc — runbook and rollback documentation coverage check"""

from __future__ import annotations

from pathlib import Path

from governance.audit.schemas import AuditSeverity, MissingRollbackDoc


class RollbackDocChecker:
    """Checks for missing rollback documentation per module."""

    _EXPECTED_MODULES = [
        "evaluation",
        "operations",
        "governance",
        "chaos",
        "executive",
    ]

    def check(self, project_root: str) -> list[MissingRollbackDoc]:
        root = Path(project_root)
        runbooks_dir = root / "production" / "runbooks"
        missing: list[MissingRollbackDoc] = []

        for module_name in self._EXPECTED_MODULES:
            module_dir = root / module_name
            if not module_dir.exists():
                continue

            runbook_path = runbooks_dir / f"{module_name}-rollback.md"
            if not runbook_path.exists():
                missing.append(
                    MissingRollbackDoc(
                        module_name=module_name,
                        expected_path=str(runbook_path),
                        severity=AuditSeverity.HIGH,
                    )
                )

        return missing
