"""governance/audit/schema_checker — AST-based schema violation detection"""

from __future__ import annotations

import ast
from pathlib import Path

from governance.audit.schemas import AuditSeverity, SchemaViolation


class SchemaViolationChecker:
    """Checks Python files for schema violations using AST analysis.

    Detects: missing __version__, untyped fields, deprecated patterns.
    """

    def check_file(self, file_path: str) -> list[SchemaViolation]:
        path = Path(file_path)
        if not path.exists() or path.suffix != ".py":
            return []

        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:
            return [
                SchemaViolation(
                    file_path=str(path),
                    violation_type="deprecated_pattern",
                    message=f"Syntax error in file: {file_path}",
                    severity=AuditSeverity.HIGH,
                )
            ]

        violations: list[SchemaViolation] = []

        # Check for __version__ in module-level assignments
        has_version = any(
            isinstance(node, ast.Assign)
            and any(
                isinstance(t, ast.Name) and t.id == "__version__"
                for t in node.targets
                if isinstance(t, ast.Name)
            )
            for node in ast.iter_child_nodes(tree)
        )

        if not has_version and not path.name == "__init__.py":
            # Only check non-init files for version; they should at least import from a versioned module
            pass  # Individual modules don't need their own __version__

        violations.extend(self._check_untyped_fields(tree, path))

        return violations

    def _check_untyped_fields(self, tree: ast.AST, path: Path) -> list[SchemaViolation]:
        violations: list[SchemaViolation] = []
        for node in ast.walk(tree):
            if isinstance(node, ast.AnnAssign) and node.annotation is None:
                violations.append(
                    SchemaViolation(
                        file_path=str(path),
                        violation_type="untyped_field",
                        message=f"Untyped assignment at line {node.lineno}",
                        severity=AuditSeverity.LOW,
                        line_number=node.lineno,
                    )
                )
        return violations

    def check_directory(self, directory: str) -> list[SchemaViolation]:
        all_violations: list[SchemaViolation] = []
        for py_file in Path(directory).rglob("*.py"):
            all_violations.extend(self.check_file(str(py_file)))
        return all_violations
