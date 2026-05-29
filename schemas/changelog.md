# Schema Changelog

## v1.0.0 (2026-05-27) â Initial Freeze

### Schemas Locked

| Schema | Version | Status |
|--------|---------|--------|
| `schemas/common.py` | 1.0.0 | Frozen |
| `schemas/auth.py` | 1.0.0 | Frozen |
| `schemas/copilot.py` | 1.0.0 | Frozen |
| `schemas/rca.py` | 1.0.0 | Frozen |
| `schemas/risk.py` | 1.0.0 | Frozen |
| `schemas/trace.py` | 1.0.0 | Frozen |
| `schemas/report.py` | 1.0.0 | Frozen |

### SSE Events (v1)

| Event | Format |
|-------|--------|
| Token delta | `copilot.delta.v1` |
| Tool call | `tool_call.v1` |
| Tool result | `tool_result.v1` |
| Orchestrator done | `orchestrator.done.v1` |
| Error | `orchestrator.error.v1` |

### OpenAPI Spec

- Endpoint: `/openapi.json` (FastAPI auto-generated)
- Version: `1.0.0` (from `configs/settings.py APP_VERSION`)
- Format: OpenAPI 3.0.3

---

## Template for Future Changes

### vX.Y.Z (YYYY-MM-DD)

**Type:** MAJOR / MINOR / PATCH

**Changes:**
- [ ] Field added/removed/renamed
- [ ] Endpoint added/removed
- [ ] SSE event format changed

**Migration:**
- [ ] Frontend codegen re-run
- [ ] Consumer impact assessed
- [ ] ADR filed (if MAJOR)
- [ ] Git tag applied
