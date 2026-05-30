"""提示词加载器模块。

从 YAML 文件中加载并解析版本化的提示词模板，支持按名称和版本号检索。
"""

from __future__ import annotations

import os
from pathlib import Path

import yaml


_PROMPT_DIR = Path(__file__).parent / "versions"
_cache: dict[str, dict] = {}


def load_prompt_set(name: str, version: str | None = None) -> dict[str, str]:
    """从 YAML 文件中加载提示词集，可选择指定版本。

    Args:
        name: 提示词集名称（如 "rca"、"risk"、"report"、"copilot"）。
        version: 具体版本标签，为 None 时使用最新/默认版本。

    Returns:
        映射提示词键名到模板字符串的字典。

    Raises:
        FileNotFoundError: 指定的提示词集文件不存在。
        ValueError: YAML 文件中没有定义任何版本。
    """
    cache_key = f"{name}:{version or 'latest'}"
    if cache_key in _cache:
        return _cache[cache_key]

    path = _PROMPT_DIR / f"{name}_prompts.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Prompt set not found: {path}")

    with open(path, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)

    # data shape: {version: {prompts: {key: template}}}
    versions = data.get("versions", {})
    if not versions:
        raise ValueError(f"No versions defined in {path}")

    if version and version in versions:
        prompts = versions[version].get("prompts", {})
    else:
        # Use the first version as default (sorted by key for determinism)
        latest = sorted(versions.keys())[-1]
        prompts = versions[latest].get("prompts", {})

    _cache[cache_key] = prompts
    return prompts


def get_prompt(name: str, key: str, version: str | None = None) -> str:
    """根据名称和键获取单个提示词模板。

    Args:
        name: 提示词集名称。
        key: 提示词键名。
        version: 具体版本标签，为 None 时使用最新版本。

    Returns:
        提示词模板字符串。

    Raises:
        KeyError: 指定的提示词键在集合中不存在。
    """
    prompts = load_prompt_set(name, version)
    if key not in prompts:
        available = list(prompts.keys())
        raise KeyError(f"Prompt key '{key}' not found in '{name}'. Available: {available}")
    return prompts[key]


def list_prompt_sets() -> list[str]:
    """列出所有可用的提示词集。

    Returns:
        排序后的提示词集名称列表。
    """
    sets = []
    for f in _PROMPT_DIR.glob("*_prompts.yaml"):
        sets.append(f.stem.replace("_prompts", ""))
    return sorted(sets)


def clear_cache() -> None:
    """清除提示词缓存（用于测试和热重载场景）。"""
    _cache.clear()
