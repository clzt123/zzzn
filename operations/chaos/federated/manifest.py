"""Manifest parser for federated chaos replay scenarios."""

from __future__ import annotations

import threading
from typing import Optional

import yaml

from operations.chaos.federated.schemas import FederatedReplayManifest


class FederatedManifestParser:
    """Creates and parses federated chaos replay manifests.

    Supports programmatic creation and YAML-based loading.
    """

    _instance: Optional[FederatedManifestParser] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._manifests: list[FederatedReplayManifest] = []

    # -- singleton -----------------------------------------------------------

    @classmethod
    def get_instance(cls) -> FederatedManifestParser:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    # -- public API ----------------------------------------------------------

    def create(
        self,
        scenario_type: str,
        regions: list[str],
        steps: list[dict],
    ) -> FederatedReplayManifest:
        """Create a manifest programmatically."""
        manifest = FederatedReplayManifest(
            scenario_type=scenario_type,
            regions=regions,
            steps=steps,
        )
        self._manifests.append(manifest)
        return manifest

    def parse_yaml(self, filepath: str) -> FederatedReplayManifest:
        """Parse a YAML file into a FederatedReplayManifest.

        Expected YAML structure:
        ```yaml
        scenario_type: "partition"
        regions: ["us-east-1", "eu-west-1"]
        steps:
          - action: isolate
            target: us-east-1
          - action: verify
            target: eu-west-1
        ```
        """
        with open(filepath, "r", encoding="utf-8") as fh:
            raw = yaml.safe_load(fh)

        if not isinstance(raw, dict):
            raise ValueError(f"YAML root must be a mapping, got {type(raw).__name__}")

        manifest = FederatedReplayManifest(
            scenario_type=raw.get("scenario_type", "unknown"),
            regions=raw.get("regions", []),
            steps=raw.get("steps", []),
            deterministic=raw.get("deterministic", True),
        )
        self._manifests.append(manifest)
        return manifest

    # -- storage helpers -----------------------------------------------------

    @property
    def manifests(self) -> list[FederatedReplayManifest]:
        return list(self._manifests)

    def clear(self) -> None:
        self._manifests.clear()
