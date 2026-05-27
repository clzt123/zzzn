"""governance/audit/untyped_payload — detection of dict usage instead of Pydantic models"""

from __future__ import annotations

import ast
from pathlib import Path

from governance.audit.schemas import AuditSeverity, UntypedPayload


class UntypedPayloadDetector:
    """Detects function parameters typed as `dict` instead of Pydantic models."""

    def check_file(self, file_path: str) -> list[UntypedPayload]:
        path = Path(file_path)
        if not path.exists() or path.suffix != ".py":
            return []
        if path.name.startswith("test_"):
            return []

        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:
            return []

        violations: list[UntypedPayload] = []

        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                for arg in node.args.args:
                    if arg.annotation and isinstance(arg.annotation, ast.Name):
                        if arg.annotation.id == "dict":
                            violations.append(
                                UntypedPayload(
                                    file_path=str(path),
                                    function_name=node.name,
                                    parameter_name=arg.arg,
                                    line_number=arg.lineno,
                                    severity=AuditSeverity.MEDIUM,
                                )
                            )

        return violations

    def check_directory(self, directory: str) -> list[UntypedPayload]:
        all_violations: list[UntypedPayload] = []
        for py_file in Path(directory).rglob("*.py"):
            all_violations.extend(self.check_file(str(py_file)))
        return all_violations
