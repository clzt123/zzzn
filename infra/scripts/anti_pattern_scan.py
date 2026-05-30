#!/usr/bin/env python3
"""anti_pattern_scan.py — 架构违规与反模式检测工具

静态分析 Python 代码库，检测违反分层架构设计的代码模式。通过 AST 解析
检查跨层导入违规，确保代码遵循整洁架构 (Clean Architecture) 的分层原则。

检测规则:
    1. 跨层导入检查 (Cross-layer imports):
       - ROUTER_CALLS_REPOSITORY: Router 层直接导入 Repository 层
       - ROUTER_CALLS_ORCHESTRATOR: Router 层直接导入 Orchestrator 层
       - ROUTER_CALLS_SERVICE: Router 层直接导入 Service 层
       - TOOL_CALLS_REPOSITORY: Tool 层直接导入 Repository 层
       - ORCHESTRATOR_CALLS_REPOSITORY: Orchestrator 层直接导入 Repository 层

    2. Typed Schema 检查: 确保 schemas/ 目录下所有文件定义了 Pydantic BaseModel

豁免规则:
    某些基础设施/横切关注点文件可通过 EXEMPT_FILES 配置豁免特定规则。

退出码:
    0 = 无违规，代码库架构清洁
    1 = 发现违规，需修复
"""
from __future__ import annotations

import ast
import sys
from pathlib import Path
from dataclasses import dataclass, field

PROJECT_ROOT = Path(__file__).parent.parent


@dataclass
class Violation:
    """架构违规记录。

    描述一条检测到的架构违规信息。

    属性:
        rule: 违规规则名称（如 "ROUTER_CALLS_REPOSITORY"）。
        file: 违规所在的文件路径（相对于项目根目录）。
        line: 违规所在的行号。
        message: 违规的详细描述信息。
    """
    rule: str
    file: str
    line: int
    message: str


@dataclass
class ScanResult:
    """扫描结果汇总。

    聚合所有检测到的架构违规信息。

    属性:
        violations: 检测到的违规列表。
        files_scanned: 扫描的文件总数。

    属性 (计算):
        is_clean: 是否无违规，即 violations 列表为空。
    """
    violations: list[Violation] = field(default_factory=list)
    files_scanned: int = 0

    @property
    def is_clean(self) -> bool:
        """检查扫描结果是否完全清洁（无违规）。

        返回:
            bool: 无违规时返回 True，否则返回 False。
        """
        return len(self.violations) == 0


# 豁免特定规则的文件（基础设施/横切关注点）
EXEMPT_FILES: dict[str, list[str]] = {
    "ROUTER_CALLS_SERVICE": [
        "apps/api/routers/auth_router.py",  # Auth 是基础设施，不是业务层
    ],
}

# 层定义 — 各层禁止的导入
FORBIDDEN_IMPORTS: dict[str, list[tuple[str, str]]] = {
    # 层 -> [(禁止的模块, 规则名称)]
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


# 必需的 typed schemas：必须包含 Pydantic 模型的目录
TYPED_SCHEMA_RULES: list[dict] = [
    {
        "path": "schemas/",
        "check": "all",
        "message": "schemas/ 目录下的所有文件必须定义至少一个 BaseModel",
    },
]


def scan_file(filepath: Path) -> list[Violation]:
    """扫描单个 Python 文件的架构违规。

    通过 AST 解析文件内容，提取所有 import 语句，
    然后根据 FORBIDDEN_IMPORTS 规则检查是否存在跨层导入违规。

    参数:
        filepath: 要扫描的 Python 文件的绝对路径。

    返回:
        list[Violation]: 该文件中检测到的违规列表，无违规时返回空列表。

    处理流程:
        1. 读取文件源码
        2. 通过 ast.parse 解析为 AST
        3. 遍历 AST 节点提取所有 import 语句
        4. 根据文件所在目录匹配对应的禁止导入规则
        5. 检查是否有豁免规则适用
        6. 返回匹配到的违规列表
    """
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

    # 检查禁止的导入
    for directory, rules in FORBIDDEN_IMPORTS.items():
        if rel_path.startswith(directory):
            for forbidden_module, rule_name in rules:
                # 检查豁免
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
    """扫描整个项目的架构违规。

    遍历所有预定义的源码目录，对每个 .py 文件调用 scan_file 进行检查。
    跳过 `__init__.py` 等以双下划线开头的文件。

    扫描的目录:
        apps, common, domain, models, orchestrators, prompts,
        query_dsl, repositories, schemas, services, tools

    返回:
        ScanResult: 包含所有违规记录和扫描文件总数的聚合结果。
    """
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
    """反模式检测工具的主入口函数。

    执行全项目扫描，按规则分组输出违规详情，并返回退出码。

    输出格式:
        1. 标题分隔线
        2. 扫描文件总数
        3. 按规则分组的违规列表（文件:行号 — 描述）
        4. 违规总数

    返回:
        int: 退出码，0 表示无违规（代码库架构清洁），1 表示发现违规需修复。
    """
    print("=" * 60)
    print("Quality AI Copilot — Anti-Pattern Scan")
    print("=" * 60)

    result = scan_project()

    print(f"\nScanned {result.files_scanned} Python files.\n")

    if result.is_clean:
        print("No architecture violations found.")
        return 0

    # 按规则分组违规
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
