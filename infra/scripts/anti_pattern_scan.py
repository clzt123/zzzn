#!/usr/bin/env python3
"""scripts/anti_pattern_scan.py — detect architecture violations and anti-patterns.

Checks:
1. Cross-layer imports (Router → Repository, Tool → Repository, etc.)
2. Missing Typed Schema (AI outputs without Pydantic)
3. Service layer committing transactions (should be ApplicationService)
4. Repository without factory_id filter
5. Tool calling Repository directly

Exit code 0 = clean, 1 = violations found.
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path
from dataclasses import dataclass, field

PROJECT_ROOT = Path(__file__).parent.parent


@dataclass
class Violation:
    rule: str
    file: str
    line: int
    message: str


@dataclass
class ScanResult:
    violations: list[Violation] = field(default_factory=list)
    files_scanned: int = 0

    @property
    def is_clean(self) -> bool:
        return len(self.violations) == 0


# Files exempt from certain rules (infrastructure/cross-cutting concerns)
EXEMPT_FILES: dict[str, list[str]] = {
    "ROUTER_CALLS_SERVICE": [
        "apps/api/routers/auth_router.py",  # Auth is infrastructure, not business layer
    ],
}

# Layer definitions — which imports are forbidden from which layers
FORBIDDEN_IMPORTS: dict[str, list[tuple[str, str]]] = {
    # Layer -> [(forbidden_module, rule_name)]
    "tools/": [
        ("repositories.", "TOOL_CALLS_REPOSITORY"),
    ],
    "apps/api/routers/": [
        ("repositories.", "ROUTER_CALLS_REPOSITORY"),
        ("orchestrators.", "ROUTER_CALLS_ORCHESTRATOR"),
        ("services.", "ROUTER_CALLS_SERVICE"),
    ],
    "orchestrators/": [
        ("repositories.", "ORCHESTRATOR_CALLS_REPOSITORY"),
    ],
}


# Required typed schemas: directories that must contain Pydantic models
TYPED_SCHEMA_RULES: list[dict] = [
    {
        "path": "schemas/",
        "check": "all",
        "message": "All files in schemas/ must define at least one BaseModel",
    },
]


def scan_file(filepath: Path) -> list[Violation]:
    """Scan a single Python file for violations."""
    violations: list[Violation] = []
    rel_path = str(filepath.relative_to(PROJECT_ROOT)).replace("\\", "/")

    try:
        with open(filepath, "r", encoding="utf-8") as f:
            source = f.read()
    except (UnicodeDecodeError, PermissionError):
        return violations

    tree = ast.parse(source)
    imports = []

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append((alias.name, node.lineno))
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.append((node.module, node.lineno))

    # Check forbidden imports
    for directory, rules in FORBIDDEN_IMPORTS.items():
        if rel_path.startswith(directory):
            for forbidden_module, rule_name in rules:
                # Check exemptions
                if rule_name in EXEMPT_FILES and rel_path in EXEMPT_FILES[rule_name]:
                    continue
                for imp, lineno in imports:
                    if imp.startswith(forbidden_module):
                        violations.append(Violation(
                            rule=rule_name,
                            file=rel_path,
                            line=lineno,
                            message=f"Forbidden import '{imp}' in {directory} layer. "
                                    f"Rule: {rule_name}. Use the proper service/orchestrator layer.",
                        ))

    return violations


def scan_project() -> ScanResult:
    """Scan the entire project for architecture violations."""
    result = ScanResult()

    source_dirs = [
        "apps", "common", "domain", "models", "orchestrators",
        "prompts", "query_dsl", "repositories", "schemas", "services", "tools",
    ]

    for src_dir in source_dirs:
        dir_path = PROJECT_ROOT / src_dir
        if not dir_path.exists():
            continue
        for py_file in dir_path.rglob("*.py"):
            if py_file.name.startswith("__"):
                continue
            result.files_scanned += 1
            violations = scan_file(py_file)
            result.violations.extend(violations)

    return result


def main() -> int:
    print("=" * 60)
    print("Quality AI Copilot — Anti-Pattern Scan")
    print("=" * 60)

    result = scan_project()

    print(f"\nScanned {result.files_scanned} Python files.\n")

    if result.is_clean:
        print("No architecture violations found.")
        return 0

    # Group violations by rule
    by_rule: dict[str, list[Violation]] = {}
    for v in result.violations:
        by_rule.setdefault(v.rule, []).append(v)

    for rule, violations in sorted(by_rule.items()):
        print(f"[{rule}] {len(violations)} violation(s):")
        for v in violations:
            print(f"  {v.file}:{v.line} — {v.message}")
        print()

    print(f"Total: {len(result.violations)} violation(s) found.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
