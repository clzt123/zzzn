"""governance/audit/cross_layer — cross-layer import violation detection"""

from __future__ import annotations

import ast
from pathlib import Path

from governance.audit.schemas import AuditSeverity, CrossLayerImportViolation


# Forbidden import patterns: lower layer must not import from upper layer
_FORBIDDEN_LAYER_IMPORTS: dict[str, list[str]] = {
    "common/": [],
    "domain/": ["services/", "orchestrators/", "api/", "worker/", "apps/"],
    "services/": ["orchestrators/", "api/", "worker/", "apps/"],
    "repositories/": ["services/", "orchestrators/", "api/", "worker/", "apps/"],
    "tools/": ["orchestrators/", "api/", "worker/", "apps/"],
    "operations/": ["apps/", "orchestrators/", "services/", "tools/", "api/", "worker/"],
    "governance/": ["apps/", "orchestrators/", "services/", "tools/", "api/", "worker/"],
    "evaluation/": ["apps/", "orchestrators/", "services/", "tools/", "api/", "worker/"],
    "executive/": ["apps/", "orchestrators/", "services/", "tools/", "api/", "worker/"],
    "chaos/": ["apps/", "orchestrators/", "services/", "tools/", "api/", "worker/"],
}


class CrossLayerImportDetector:
    """Detects forbidden cross-layer imports via AST analysis."""

    def __init__(self, forbidden_rules: dict[str, list[str]] | None = None) -> None:
        self._forbidden = forbidden_rules or _FORBIDDEN_LAYER_IMPORTS

    def _infer_layer(self, file_path: str) -> str | None:
        """Infer which layer a file belongs to based on its path."""
        for layer in self._forbidden:
            if f"/{layer}" in file_path.replace("\\", "/") or file_path.replace("\\", "/").startswith(layer):
                return layer
        return None

    def check_file(self, file_path: str) -> list[CrossLayerImportViolation]:
        path = Path(file_path)
        if not path.exists() or path.suffix != ".py":
            return []

        source_layer = self._infer_layer(file_path)
        if source_layer is None:
            return []

        forbidden_targets = self._forbidden.get(source_layer, [])
        if not forbidden_targets:
            return []

        try:
            tree = ast.parse(path.read_text(encoding="utf-8"))
        except SyntaxError:
            return []

        violations: list[CrossLayerImportViolation] = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    self._check_import(
                        violations, alias.name, node.lineno, file_path, source_layer, forbidden_targets
                    )
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    self._check_import(
                        violations, node.module, node.lineno, file_path, source_layer, forbidden_targets
                    )

        return violations

    def _check_import(
        self,
        violations: list[CrossLayerImportViolation],
        module_name: str,
        lineno: int,
        file_path: str,
        source_layer: str,
        forbidden_targets: list[str],
    ) -> None:
        import_path = module_name.replace(".", "/") + "/"
        for target in forbidden_targets:
            if import_path.startswith(target):
                violations.append(
                    CrossLayerImportViolation(
                        source_file=file_path,
                        target_module=module_name,
                        import_statement=f"import {module_name}",
                        violation_rule=f"Layer '{source_layer}' must not import from '{target}'",
                        severity=AuditSeverity.CRITICAL,
                    )
                )
                return

    def check_directory(self, directory: str) -> list[CrossLayerImportViolation]:
        all_violations: list[CrossLayerImportViolation] = []
        for py_file in Path(directory).rglob("*.py"):
            all_violations.extend(self.check_file(str(py_file)))
        return all_violations
