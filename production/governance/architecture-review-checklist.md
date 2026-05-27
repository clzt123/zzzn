# Architecture Review Checklist

> Quality AI Copilot v1.0.0 | Last updated: 2026-05-27

## Pre-Review (Author)

- [ ] PR description links to design spec or ADR
- [ ] All new files have `__version__ = "1.0.0"` (or incremented per semver)
- [ ] No cross-layer calls introduced (API→AppService→Orchestrator→DomainService→Repository chain)
- [ ] New AI outputs are Pydantic/dataclass typed — no raw dicts
- [ ] SSE events use versioned types (`copilot.delta.v1`, etc.)
- [ ] New MES adapter methods follow ABC protocol
- [ ] No raw SQL/Cypher — all queries parameterized
- [ ] No Tool→Repository direct calls — all go through DomainService
- [ ] UoW wraps all write operations
- [ ] factory_id present in all data access paths

## Review (Architecture Lead)

### Layer Discipline
- [ ] **L7 (Frontend)**: Uses generated TypeScript types from OpenAPI — no hand-written API types
- [ ] **L6 (API Router)**: Middleware chain intact (Tracing→Auth→Factory→RateLimit→Audit)
- [ ] **L5 (Application Service)**: Orchestrates use cases; no direct DB access
- [ ] **L4 (Orchestrator)**: LangGraph state machine; tool dispatch via registry
- [ ] **L3 (Domain Service)**: Business logic only; returns typed entities
- [ ] **L2 (Repository)**: Data access only; no business logic
- [ ] **L1 (Infrastructure)**: Accessed through Repository only

### Contract Compliance
- [ ] API routes match OpenAPI spec (no undocumented endpoints)
- [ ] Response schemas match OpenAPI definitions
- [ ] Error responses follow standard format: `{"success":false,"error":{"code":"...","message":"..."}}`

### Versioning
- [ ] Schema version incremented if fields added/removed/changed
- [ ] SSE event version incremented if payload shape changes
- [ ] Backward compatibility maintained within same major version

### Security
- [ ] New endpoints require JWT authentication (unless on PUBLIC_PATHS list)
- [ ] X-Factory-Id validated against allowed factories
- [ ] New user inputs pass through InputGuard
- [ ] New AI outputs pass through OutputGuard + HallucinationDetector
- [ ] No secrets in code (use environment variables)

### Observability
- [ ] New spans carry all 7 required attributes
- [ ] Error paths log with appropriate severity
- [ ] Metric counters for new workflows

## Post-Review (QA)

- [ ] Tests cover new functionality
- [ ] Anti-pattern scan passes: `python scripts/anti_pattern_scan.py`
- [ ] Tenant isolation tests pass for any new data paths
