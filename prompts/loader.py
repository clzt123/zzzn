"""prompts/loader.py — load and resolve versioned prompt templates"""
from __future__ import annotations

import os
from pathlib import Path

import yaml


_PROMPT_DIR = Path(__file__).parent / "versions"
_cache: dict[str, dict] = {}


def load_prompt_set(name: str, version: str | None = None) -> dict[str, str]:
    """Load a prompt set from YAML, optionally selecting a specific version.

    Args:
        name: Prompt set name (e.g. "rca", "risk", "report", "copilot")
        version: Specific version tag, or None for the latest/default

    Returns:
        Dict mapping prompt key names to template strings.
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
    """Get a single prompt template by name and key."""
    prompts = load_prompt_set(name, version)
    if key not in prompts:
        available = list(prompts.keys())
        raise KeyError(f"Prompt key '{key}' not found in '{name}'. Available: {available}")
    return prompts[key]


def list_prompt_sets() -> list[str]:
    """List all available prompt sets."""
    sets = []
    for f in _PROMPT_DIR.glob("*_prompts.yaml"):
        sets.append(f.stem.replace("_prompts", ""))
    return sorted(sets)


def clear_cache() -> None:
    """Clear the prompt cache (useful for testing and hot-reload)."""
    _cache.clear()
