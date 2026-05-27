# Final Security Posture — RC-1

> Quality AI Copilot v1.0.0 | Assessment Date: 2026-05-27 | Risk Level: LOW

## 1. Security Assessment Summary

| Dimension | Result | Reference |
|---|---|---|
| Red Team Attack Block Rate | 100% (36/36) | security-red-team-report.json |
| Tenant Isolation | 0 leaks across 5 layers | tenant-isolation-report.json |
| Chaos Resilience | 29/29 tests pass | chaos-resilience-report.json |
| Anti-Pattern Violations | 0 across 144 files | anti_pattern_scan.py |
| Dependency CVEs | PENDING SCAN | See §7 |
| Container Image Scan | PENDING SCAN | See §7 |
| Secrets Exposure | 0 (secrets in .env.staging, not committed) | Manual audit |

## 2. Audit Trail Policy

### What is logged (every request):

| Field | Source | Retention |
|---|---|---|
| trace_id | Generated at API ingress | 30 days (Loki) |
| timestamp | Nginx / structlog | 30 days |
| user_id | JWT subject claim | 30 days |
| factory_id | X-Factory-Id header | 30 days |
| method + path | HTTP request | 30 days |
| status_code | HTTP response | 30 days |
| response_time_ms | Nginx upstream timing | 30 days |
| llm_model | Orchestrator span | 30 days |
| tokens_used | LLM API response | 90 days (cost tracking) |
| tool_name | Tool execution span | 30 days |
| error_message | Exception handler | 30 days |

### What is NOT logged:

- Request body (may contain proprietary process data)
- LLM prompt content (may contain factory IP)
- MES raw response data (stored in raw_data field, not logs)

## 3. Prompt Retention Policy

| Artifact | Retention | Rationale |
|---|---|---|
| User queries | 7 days (operational), then anonymized | Debugging + cost tracking |
| LLM prompts (system) | Indefinite (versioned in repo) | Reproducibility |
| LLM responses | 7 days (operational), then anonymized | Quality monitoring |
| Guardrail flags | 90 days | Security incident investigation |
| Token usage aggregates | 90 days | Billing + cost optimization |

## 4. Token Usage Retention

- **Granular**: per-user, per-workflow, per-model
- **Retention**: 90 days raw, 1 year aggregated
- **Access**: Admin role only
- **Export**: Monthly CSV export for billing

## 5. Tenant Data Isolation Statement

Quality AI Copilot enforces tenant isolation at **5 independent layers**:

1. **PostgreSQL**: `factory_id` in every WHERE clause; parameterized queries
2. **Neo4j**: Cypher queries scoped to Factory node; cross-factory traversal blocked
3. **Milvus**: Collection partitions by factory; filter expression mandatory
4. **Redis**: Key prefix `{factory_id}:{resource}:{id}`; unprefixed keys rejected
5. **SSE**: Connection scoped to factory; event routing by factory_id

**Verified**: 21 penetration tests across all 5 layers, 0 cross-factory data leakage events.

## 6. API Access Logging Policy

| Access Level | Scope | Auth Required |
|---|---|---|
| Public | `/health`, `/docs`, `/openapi.json` | No |
| Authenticated | `/api/v1/*` | JWT Bearer token |
| Factory-Scoped | All business endpoints | JWT + valid X-Factory-Id |
| Admin | `/api/v1/admin/*` (future) | JWT + admin role |

## 7. Secret Rotation Procedure

### Rotation Frequency

| Secret | Rotation Period | Method |
|---|---|---|
| JWT Secret Key | 90 days | Rolling — grace period 24h |
| DeepSeek API Key | Per provider policy | Zero-downtime: old key valid for 1h overlap |
| PostgreSQL Password | 90 days | Requires planned maintenance window |
| Neo4j Password | 90 days | Requires planned maintenance window |
| Grafana Admin Password | 90 days | Manual via GF_SECURITY_ADMIN_PASSWORD |

### Rotation Steps
1. Generate new secret: `openssl rand -hex 32`
2. Add new secret to `.env.staging` (append `_NEW`)
3. Update service config to try NEW, fall back to OLD
4. Deploy → verify → remove OLD from config → deploy again

## 8. Least Privilege Matrix

| Role | PostgreSQL | Neo4j | Milvus | Redis | MES API | LLM API |
|---|---|---|---|---|---|---|
| API Service | SELECT, INSERT, UPDATE | READ, WRITE (scoped) | SEARCH, INSERT | READ, WRITE (scoped) | READ | FULL |
| Worker | SELECT, INSERT, UPDATE | READ, WRITE | INSERT | READ, WRITE | READ | FULL |
| Embedding | — | — | SEARCH | — | — | — |
| Grafana | SELECT (read-only) | — | — | — | — | — |

## 9. Compliance Gaps

| Gap | Severity | Mitigation | Target |
|---|---|---|---|
| Dependency CVE scan not run | Medium | Integrate `pip-audit` / `safety` in CI | Phase 12 |
| Container image scan not run | Medium | Integrate Trivy / Grype in CI | Phase 12 |
| No DLP (Data Loss Prevention) on logs | Low | Review log redaction rules | v1.1 |
| No SIEM integration | Low | Future: ship audit logs to SIEM | v1.1 |
| PII in MES data (operator IDs) | Low | Operator IDs are employee IDs — scope access by factory | Review |

## 10. Scan Commands (To Be Executed in CI)

```bash
# Dependency CVE scan
pip-audit --requirement <(pip freeze)

# Container image scan
trivy image quality-ai-copilot-api:rc1

# Secrets exposure scan
git leak detect --source . --verbose

# License compliance
pip-licenses --format=json --output=production/compliance/licenses.json
```
