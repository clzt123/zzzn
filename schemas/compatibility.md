# Schema Compatibility Matrix

## Consumer → Provider

| Consumer | Provider | Version | Compatible |
|----------|----------|---------|------------|
| Frontend `types/api-types.ts` | Backend `schemas/*.py` | 1.0.0 ↔ 1.0.0 | Yes |
| SSE Client `lib/sse/client.ts` | Copilot Router SSE | v1 ↔ v1 | Yes |
| Celery Worker Tasks | Domain Services | 1.0.0 ↔ 1.0.0 | Yes |
| Tool Registry IO | Orchestrator State | 1.0.0 ↔ 1.0.0 | Yes |

## API Prefix

| Prefix | Version | Status |
|--------|---------|--------|
| `/api/v1/` | 1.x | Active |
| `/api/v2/` | — | Reserved |

## Breaking Change Impact

| Change | Frontend | Worker | Tests | CI |
|--------|----------|--------|-------|----|
| Remove field | TypeScript build fails | Runtime AttributeError | Test failures | CI blocks merge |
| Rename field | TypeScript build fails | Runtime AttributeError | Test failures | CI blocks merge |
| Change field type | TypeScript build fails | Pydantic validation error | Test failures | CI blocks merge |
| Add required field | TypeScript build fails | Pydantic validation error | Test failures | CI blocks merge |
| Add optional field | No impact | No impact | No impact | Green |

## Known Gaps (v1.0.0)

- No `schema_version` field in API response metadata (planned for v1.1.0)
- No automated consumer-driven contract tests (planned)
- No CI-enforced schema compatibility check (planned)
- No deprecated field sunset policy (planned for v1.1.0)
