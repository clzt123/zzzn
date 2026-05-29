"""governance/audit/observability — missing observability detection"""

from __future__ import annotations

import ast
from pathlib import Path

from governance.audit.schemas import AuditSeverity, ObservabilityGap


class ObservabilityGapDetector:
    """Detects missing observability instrumentation in source files."""

    _METRICS_KEYWORDS = ["counter", "gauge", "histogram", "metric", "metrics", "prometheus"]
    _TRACING_KEYWORDS = ["trace", "span", "tracer", "tracing", "opentelemetry"]
    _LOGGING_KEYWORDS = ["logger", "logging", "log.", "logger."]

    def check_file(self, file_path: str) -> list[ObservabilityGap]:
        path = Path(file_path)
        if not path.exists() or path.suffix != ".py":
            return []
        if path.name.startswith("__") and path.name.endswith("__.py"):
            return []
        if path.name.startswith("test_"):
            return []

        try:
            source = path.read_text(encoding="utf-8")
            tree = ast.parse(source)
        except SyntaxError:
            return []

        gaps: list[ObservabilityGap] = []

        # Check for function definitions without logging
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                func_source = ast.get_source_segment(source, node)
                if func_source:
                    if not any(kw in func_source for kw in self._LOGGING_KEYWORDS):
                        gaps.append(
                            ObservabilityGap(
                                file_path=str(path),
                                gap_type="missing_logging",
                                function_name=node.name,
                                message=f"Function '{node.name}' lacks logging instrumentation",
                                severity=AuditSeverity.LOW,
                            )
                        )

        return gaps

    def check_directory(self, directory: str) -> list[ObservabilityGap]:
        all_gaps: list[ObservabilityGap] = []
        for py_file in Path(directory).rglob("*.py"):
            all_gaps.extend(self.check_file(str(py_file)))
        return all_gaps
