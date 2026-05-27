"""neural/fabric/ontology_versioner — ontology version manager"""

from __future__ import annotations

import uuid
from datetime import datetime

from neural.fabric.schemas import OntologyVersion


class OntologyVersionManager:
    """Manages semantic ontology versioning with semver."""

    def version(self, data: dict | None = None) -> dict:
        payload = data or {}
        major = payload.get("major", 1)
        minor = payload.get("minor", 0)
        patch = payload.get("patch", 0)
        previous_version = payload.get("previous_version")

        semver = f"{major}.{minor}.{patch}"
        changelog = payload.get("changelog", [])
        breaking_changes = payload.get("breaking_changes", major > 0 and minor == 0 and patch == 0)

        # Generate compatible versions list
        compatible = []
        if previous_version is None:
            compatible.append(semver)
        else:
            for v in range(minor + 1):
                compatible.append(f"{major}.{v}.x")

        return {
            "ontology_name": payload.get("ontology_name", "neural-fabric-ontology"),
            "major": major,
            "minor": minor,
            "patch": patch,
            "semver": semver,
            "changelog": changelog,
            "breaking_changes": breaking_changes,
            "compatible_versions": compatible,
            "versioned_at": datetime.utcnow(),
            "previous_version": previous_version,
        }

    def to_schema(self, result: dict) -> OntologyVersion:
        return OntologyVersion(
            id=result.get("id", uuid.uuid4().hex),
            ontology_name=result.get("ontology_name", "neural-fabric-ontology"),
            major=result.get("major", 1),
            minor=result.get("minor", 0),
            patch=result.get("patch", 0),
            semver=result.get("semver", "1.0.0"),
            changelog=result.get("changelog", []),
            breaking_changes=result.get("breaking_changes", False),
            compatible_versions=result.get("compatible_versions", []),
            versioned_at=result.get("versioned_at", datetime.utcnow()),
            previous_version=result.get("previous_version"),
        )
