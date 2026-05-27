# Quality AI Copilot v1.0.0-RC1 — Release Notes

> Release Candidate: RC-1 | Date: 2026-05-27 | Status: STAGING VALIDATED

## Overview

Quality AI Copilot is an industrial AI platform for Foxconn process quality management, providing RCA analysis, real-time copilot chat, RAG knowledge retrieval, tool execution against MES systems, and automated report generation.

## Version Matrix

| Component | Version | Frozen |
|---|---|---|
| Backend API | v1.0.0 | Yes |
| Frontend (Next.js) | v1.0.0 | Yes |
| Schema (8 files) | v1.0.0 | Yes |
| SSE Events (5 types) | v1 | Yes |
| Prompts (3 guardrails) | v1.0.0 | Yes |
| MES Adapters (3: foxconn, dispatch, mock) | v1.0.0 | Yes |
| Docker Base Images | pinned | Yes |

## New in RC-1

### Staging Infrastructure
- 18-service docker-compose.staging.yml with CPU/memory limits per container
- Frontend Dockerfile (Next.js 14 standalone, multi-stage build)
- SSL/TLS Nginx config (TLSv1.2/1.3, HTTP→HTTPS redirect)
- Worker and Embedding HEALTHCHECK
- PostgreSQL init-db.sql (pg_stat_statements, uuid-ossp, pgcrypto)
- FactoryMiddleware + RateLimitMiddleware registered in middleware chain

### MES Integration
- FoxconnMESAdapter: all 11 protocol methods via httpx.AsyncClient
- Field mapping: Foxconn Chinese/English field names → unified DTO
- Defect code mapping: 16 Foxconn codes + 11 Chinese codes → DefectCategory enum
- 57 MES validation tests (mock mode + opt-in real mode)

### Observability
- Grafana dashboards: API Latency + SSE Connections (provisioned via YAML)
- Loki configuration for log aggregation
- SLO alert definitions (API error rate, latency, SSE TTFB, connections)

### Operational
- Go-live runbook: deployment order, rollback, smoke tests, canary plan
- First-24h monitoring checklist (hour-by-hour)
- 5 operational runbooks for known incidents
- Release audit report with architecture discipline verification

## Test Results

| Suite | Tests | Result |
|---|---|---|
| Unit | 300+ | PASS |
| Integration | 100+ | PASS |
| Security (Red Team) | 82 | 36/36 attacks blocked |
| Chaos (Resilience) | 29 | 29/29 PASS |
| Tenant Isolation | 21 | 0 leaks across 5 layers |
| MES Validation | 57 | PASS (mock mode) |
| Anti-Pattern Scan | 144 files | 0 violations |
| **Total** | **620+** | **0 failed** |

## Performance Benchmarks (Synthetic)

| Workflow | p95 (ms) | SLO | Status |
|---|---|---|---|
| SSE Copilot TTFB | 2,211 | <3,000 | PASS |
| SSE Copilot Total | 6,819 | <30,000 | PASS |
| RCA Analysis | 12,826 | <30,000 | PASS |
| RAG Retrieval | 197 | <500 | PASS |
| Tool Execution (p50) | 534 | <2,000 | PASS |
| Report 8D | 19,498 | <60,000 | PASS |

## Known Limitations

1. **DeepSeek API rate limit**: ~20 concurrent RCA calls. Mitigation: local rate limiter + ModelRouter fallback planned for v1.1.
2. **Neo4j deep traversal**: depth > 5 mitigated to 4-hop limit with materialized paths.
3. **SSE buffer memory**: 500 concurrent connections → auto-disconnect idle > 5min planned.
4. **Base64 injection detection**: caught but at medium risk; decode+rescan planned for v1.1.
5. **Unicode homoglyph attacks**: partially caught; Unicode normalization planned for v1.1.

## Upgrade Notes

- This is the inaugural release. No upgrade path from prior versions.
- Schema v1.0.0 is frozen. Future changes require schema evolution workflow per [governance baseline](../governance/schema-evolution-workflow.md).
- All SSE events use v1 suffix (`copilot.delta.v1`, etc.). New event types require version negotiation.

## Artifacts

- [RELEASE_MANIFEST.json](RELEASE_MANIFEST.json) — full file inventory with SHA-256 hashes
- [ARCHITECTURE_BASELINE.md](ARCHITECTURE_BASELINE.md) — architecture snapshot as of RC-1
- [SBOM.json](SBOM.json) — Software Bill of Materials (CycloneDX 1.4)
