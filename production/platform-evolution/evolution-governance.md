# Evolution Governance

> Quality AI Copilot | From v1.0.0 | Effective: 2026-05-27

## 1. Schema Evolution: v1 → v2

### When to Bump Major Version (v1 → v2)
- Remove a field from any schema
- Change a field type
- Rename a field
- Remove a supported SSE event type
- Change API contract (breaking)

### When to Bump Minor Version (v1.0 → v1.1)
- Add optional field to schema
- Add new enum value
- Add new SSE event type
- Add new MES adapter method
- Add new API endpoint

### Evolution Process
1. **Propose**: Schema Change Request (SCR) document in `production/platform-evolution/scr/`
2. **Review**: Architecture Review Checklist (per governance)
3. **Implement**: Code change + migration + backward compat layer
4. **Test**: Full test suite + integration + tenant isolation
5. **Deprecate**: Old version enters deprecation window
6. **Remove**: After deprecation window expires

## 2. Orchestrator Upgrade Policy

### LangGraph Version Upgrades
- **Patch** (0.1.x → 0.1.y): Standard CI + deploy
- **Minor** (0.1.x → 0.2.0): Requires full regression test + staging validation
- **Major** (0.x → 1.0): Requires design review + migration plan + canary

### Agent Graph Changes
- Adding a new tool node: Minor version bump
- Changing state machine topology: Major version bump
- Removing a tool: Deprecation window required

## 3. Prompt Version Rollout Strategy

### Prompt Changelog
Every prompt change must be recorded in `prompts/CHANGELOG.md`:

```markdown
## [1.0.1] - 2026-06-15
### Changed
- rca_analyze: reduced few-shot examples from 5 to 2 (token optimization)
- copilot_chat: added factory_name context variable

### Added
- report_8d: new section for corrective action timeline
```

### Rollout
- **Shadow mode** (1 day): New prompt runs in parallel, results compared but not served
- **10% canary** (1 day): Gradual rollout with quality monitoring
- **100%** (after validation)

### Rollback
- Prompt versions are stored in git
- Revert to previous version = git checkout + deploy
- No code change required

## 4. Feature Flag Lifecycle

```
Experimental → Beta → GA → Deprecated → Removed
    ↓           ↓      ↓        ↓          ↓
  Internal   10%    100%    Warning   2 versions
  only      users  users   period     after GA
```

### Current Feature Flags

| Flag | Stage | Owner |
|---|---|---|
| ENABLE_RCA_AGENT | GA | Backend |
| ENABLE_RISK_AGENT | GA | Backend |
| ENABLE_TRACE_AGENT | GA | Backend |
| ENABLE_REPORT_AGENT | GA | Backend |
| ENABLE_COPILOT_AGENT | GA | Backend |
| ENABLE_STREAMING | GA | Backend |
| ENABLE_ALERT_PUSH | Experimental | Backend |
| ENABLE_COST_TRACKING | GA | Backend |

### Adding a Feature Flag
1. Add to `configs/settings.py` → `FeatureFlags`
2. Add to `.env.staging` (default: `false`)
3. Gate code behind `if settings.features.NEW_FLAG:`
4. Document in this file

## 5. Deprecation Policy

### Deprecation Timeline

```
T+0:     Announce deprecation (changelog, API docs)
T+30d:   Deprecation warning in API responses
T+60d:   Deprecated feature disabled by default (feature flag off)
T+90d:   Code removed
```

### Deprecation Checklist
- [ ] Changelog entry
- [ ] API response warning header: `X-Deprecated: true`
- [ ] Migration guide for affected consumers
- [ ] Feature flag created (if not exists)
- [ ] 30-day notice given to all factory users
- [ ] Removal verified in staging before production
- [ ] Git tag created at removal point

## 6. Migration Playbook

### Database Migrations
```bash
# 1. Create migration
alembic revision --autogenerate -m "add_column_x"

# 2. Review generated migration
# Verify: no data loss, backward compatible

# 3. Apply to staging
alembic upgrade head

# 4. Verify staging
pytest tests/ --tb=no -q

# 5. Apply to production (during maintenance window if breaking)
alembic upgrade head

# 6. Verify production
python production/go-live/smoke-tests.py
```

### Rollback
```bash
alembic downgrade -1
```

**Rule**: Never downgrade a migration that drops a column or table. Restore from backup instead.

## 7. Version Compatibility Matrix

| Backend | Frontend | Schema | SSE Events | Compatible? |
|---|---|---|---|---|
| v1.0.0 | v1.0.0 | v1.0.0 | v1 | Yes |
| v1.1.0 | v1.0.0 | v1.0.0 | v1 | Yes (backward compat) |
| v1.1.0 | v1.1.0 | v1.0.0 | v1 | Yes |
| v2.0.0 | v1.x.x | v2.0.0 | v1+v2 | No (frontend must upgrade) |
