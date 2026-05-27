"""certification — Phase 12: Autonomous Readiness Certification (Level 0–4).

Governance Rules (Mandatory):
    1. All autonomy level assessments MUST be evidence-based with documented criteria.
    2. All certifications (replay, rollback, chaos, explainability, tenant, governance) MUST be independently verifiable.
    3. All certifications MUST be revocable with clear revocation conditions.
    4. All certification evidence MUST be content-addressed via SHA-256.
    5. All autonomous readiness reports MUST be Grafana-exportable with gauge panels.
    6. No Level 4 (full autonomy) certification SHALL be granted without human-in-the-loop gate verification.
"""

from __future__ import annotations

__version__: str = "1.0.0"
