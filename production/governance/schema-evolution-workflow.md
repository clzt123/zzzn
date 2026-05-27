# Schema Evolution Workflow

> Quality AI Copilot v1.0.0 | Effective: 2026-05-27

## Rules

1. **Schema v1.0.0 is frozen.** Any change requires version increment.
2. **Backward-compatible changes** (add optional field, add enum value) → MINOR bump (e.g., v1.0.0 → v1.1.0).
3. **Breaking changes** (remove field, change type, rename) → MAJOR bump (e.g., v1.0.0 → v2.0.0).
4. **SSE event changes** require new event type (e.g., `copilot.delta.v2`). Old type must coexist during deprecation window.
5. **All schema changes require Architecture Lead approval.**

## Process

### Step 1: Propose
- Create a `schemas/changelog/YYYY-MM-DD-<description>.md` entry.
- Document: what changes, why, backward compatibility impact.

### Step 2: Implement
- Update schema file with new `__version__`.
- Add new fields with defaults (for backward compat).
- For breaking changes: create new schema file, deprecate old.

### Step 3: Migrate
- Update all consumers (API, frontend, tests).
- Run full test suite — must stay at 620+ passing.
- Run anti-pattern scan — must stay at 0 violations.

### Step 4: Review
- Architecture Review Checklist completed.
- Architecture Lead sign-off.

### Step 5: Release
- Update RELEASE_MANIFEST.json.
- Tag with new version.
- Archive old schema version in `production/archives/`.

## Deprecation Window

| Change Type | Deprecation Window |
|---|---|
| Schema field removal | 2 minor versions (e.g., deprecated in v1.1, removed in v1.3) |
| SSE event type | 1 minor version (old type marked deprecated, new type preferred) |
| MES adapter method | 1 minor version |

## Current Schema Versions

| Schema | Version | Status |
|---|---|---|
| common.py | 1.0.0 | FROZEN |
| auth.py | 1.0.0 | FROZEN |
| rca.py | 1.0.0 | FROZEN |
| risk.py | 1.0.0 | FROZEN |
| trace.py | 1.0.0 | FROZEN |
| report.py | 1.0.0 | FROZEN |
| copilot.py | 1.0.0 | FROZEN |
| adapters/mes/models.py | 1.0.0 | FROZEN |
