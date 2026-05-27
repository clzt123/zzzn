# Architecture Decisions

**用途:** 架构决策记录 (ADR — Architecture Decision Records)。

**Owner:** Platform Architect

**ADR 格式:**

```markdown
# ADR-NNN: Title

**Status:** proposed | accepted | deprecated | superseded
**Date:** YYYY-MM-DD
**Deciders:** [names]

## Context
What is the issue that we're seeing that is motivating this decision or change?

## Decision
What is the change that we're proposing and/or doing?

## Consequences
What becomes easier or more difficult to do because of this change?

## Alternatives Considered
What other options were considered and why weren't they chosen?
```

**Current ADRs (v1.0.0):**

| # | Title | Status |
|---|-------|--------|
| 001 | 7-Layer Architecture with LangGraph Orchestrators | Accepted |
| 002 | Contract-First Frontend with OpenAPI Codegen | Accepted |
| 003 | Query DSL Registry for SQL/Cypher Security | Accepted |
| 004 | SSE Streaming with Versioned Events | Accepted |
| 005 | Tool Registry with Purity Classification | Accepted |
| 006 | Multi-Tenant Isolation via factory_id | Accepted |

**Rule:** 任何跨层调用豁免、架构边界变更、或新增外部依赖必须通过 ADR 记录。

**Verification Checklist:**
- [ ] 每个架构决策有对应的 ADR
- [ ] 已废弃的 ADR 标记为 superseded
- [ ] ADR 在 PR review 中被引用
