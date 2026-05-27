# Release Approval Process

> Quality AI Copilot v1.0.0 | Effective: 2026-05-27

## Gate Model

```
Feature Branch → PR → Code Review → CI Pass → Architecture Review → QA Sign-off → Security Review → Staging Deploy → Smoke Tests → RC Tag → Go/No-Go → Production Deploy
```

## Stage Gates

### Gate 1: Code Review
- **Required**: 1 approving review from team member
- **Checks**: lint, typecheck, unit tests, integration tests
- **Auto-block**: failing CI, merge conflicts

### Gate 2: Architecture Review
Required when PR:
- Adds/changes API endpoints
- Modifies schema files
- Adds new service or layer
- Changes data flow
- Introduces new external dependency

Review against [architecture-review-checklist.md](architecture-review-checklist.md).

### Gate 3: QA Sign-off
- **Required**: All tests pass (620+), no regressions
- **Required for new features**: Test cases added
- **Auto-block**: any test failure, any anti-pattern violation

### Gate 4: Security Review
Required when PR:
- Modifies guardrails (InputGuard, OutputGuard, HallucinationDetector)
- Changes authentication/authorization
- Modifies tenant isolation
- Adds new MES integration
- Touches data access layer

Review includes:
- [ ] Red team test run: `pytest tests/security/red_team/ -v`
- [ ] Tenant isolation run: `pytest tests/security/isolation_testing/ -v`
- [ ] Anti-pattern scan: `python scripts/anti_pattern_scan.py`

### Gate 5: Staging Deploy
- [ ] `docker-compose -f production/staging/docker-compose.staging.yml config` passes
- [ ] All services healthy
- [ ] Smoke tests pass (8 tests, ~5min)
- [ ] MES connectivity verified (if MES-affected)

### Gate 6: RC Tag
- [ ] RELEASE_MANIFEST.json updated
- [ ] RELEASE_NOTES updated
- [ ] Git tag created: `v<version>-RC<N>`

### Gate 7: Go/No-Go
See [RC1_FINAL_GO_NO_GO.md](../go-live/RC1_FINAL_GO_NO_GO.md).

Required sign-offs:
- Architecture Lead
- Security Lead
- QA Lead
- DevOps Lead
- Product Owner

## Emergency Hotfix Process (abbreviated)

1. Create hotfix branch from `main`
2. Implement fix
3. Gates 1, 3 (must-pass tests)
4. Gate 7 (Go/No-Go — may be async with post-deploy review)
5. Deploy
6. Complete Gate 2, 4 within 24 hours
