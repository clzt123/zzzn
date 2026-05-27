"""governance/audit/prompt_version — unversioned prompt detection"""

from __future__ import annotations

from pathlib import Path

from governance.audit.schemas import AuditSeverity, UnversionedPrompt


class PromptVersionChecker:
    """Checks prompt template files for version tracking."""

    _PROMPT_DIRS = ["prompts", "templates", "prompt_templates"]

    def check(self, project_root: str) -> list[UnversionedPrompt]:
        root = Path(project_root)
        unversioned: list[UnversionedPrompt] = []

        for prompt_dir_name in self._PROMPT_DIRS:
            prompt_dir = root / prompt_dir_name
            if not prompt_dir.exists():
                continue

            for prompt_file in prompt_dir.rglob("*"):
                if prompt_file.is_dir():
                    continue
                if prompt_file.suffix in (".pyc", ".pyo", ".cache"):
                    continue

                try:
                    content = prompt_file.read_text(encoding="utf-8")
                except (OSError, UnicodeDecodeError):
                    continue

                if "version" not in content.lower() and "__version__" not in content:
                    unversioned.append(
                        UnversionedPrompt(
                            prompt_path=str(prompt_file),
                            prompt_name=prompt_file.stem,
                            severity=AuditSeverity.MEDIUM,
                        )
                    )

        return unversioned
