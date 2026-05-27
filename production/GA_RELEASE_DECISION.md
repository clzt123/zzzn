# GA Release Decision — Quality AI Copilot v1.0.0

> Decision Date: 2026-05-27 | Decision Maker: Architecture Lead
> Status: **GA_APPROVED_WITH_LIMITS**

---

## Decision

```
[X] GA_APPROVED_WITH_LIMITS — Proceed to production with documented limits
[ ] GA_APPROVED — Proceed to production at full capacity
[ ] GA_BLOCKED — Not ready for production
```

## Rationale

Quality AI Copilot v1.0.0-RC1 has completed all code-level validation gates:

- **620 tests passing**, 0 failed
- **36/36 red-team attacks blocked** (100% block rate)
- **0 tenant isolation leaks** across 5 independent layers
- **29/29 chaos resilience tests** passing
- **0 anti-pattern violations** across 144 files
- **Staging infrastructure validated** (docker-compose, SSL Nginx, HEALTHCHECKs)
- **Full MES adapter implementation** (Foxconn, 11 methods, 57 tests)
- **Complete operational documentation** (deploy, rollback, smoke, canary, runbooks)

The platform is architecturally sound, securely designed, and operationally documented. The remaining gap between RC-1 and full GA is **environmental** (production provisioning, security scans, DR drills), not **code-level**. Therefore: **GA_APPROVED_WITH_LIMITS**.

---

## Operational Limits

### Maximum Recommended Concurrency

| Metric | Limit | Reason |
|---|---|---|
| **Concurrent Users** | **500** | Validated by capacity model; SSE ceiling at 500 connections |
| **SSE Connections** | **500** | Nginx single-instance ceiling; add instances to scale |
| **RCA Concurrent** | **~20** | DeepSeek API rate limit; ModelRouter fallback for overflow |
| **Tool Execution QPS** | **~100** | MES adapter latency-dependent |
| **RAG QPS** | **~200** | Milvus single-node ceiling |

### Recommended Deployment Specs

| Service | Instances | CPU | RAM | Storage |
|---|---|---|---|---|
| API (uvicorn) | 2-4 | 4-8 vCPU | 8-16 GB | — |
| Worker (Celery) | 2-4 | 2 vCPU | 4 GB | — |
| Embedding (BGE-M3) | 1-2 | 4 vCPU | 8 GB | — |
| Frontend (Next.js) | 1-2 | 1 vCPU | 1 GB | — |
| PostgreSQL | 1P + 1R | 4 vCPU | 16 GB | 100 GB SSD |
| Neo4j | 1 | 8 vCPU | 32 GB | 200 GB SSD |
| Milvus | 1-2 nodes | 8 vCPU | 32 GB | 200 GB SSD |
| Redis | 1 + Sentinel | — | 4 GB | 20 GB |
| Nginx | 2 + LB | 0.5 vCPU | 512 MB | — |

### Monthly Token Cost Forecast

| Scenario | Users | Monthly LLM Cost | Monthly Infra Cost | Total TCO |
|---|---|---|---|---|
| Conservative (100 users) | 100 | ~$2,500 | ~$2,000 | ~$4,500 |
| **Target (500 users)** | **500** | **~$12,600** | **~$5,000** | **~$17,600** |
| Growth (1000 users) | 1000 | ~$25,200 | ~$12,000 | ~$37,200 |
| Multi-factory (4 × 500) | 2000 | ~$50,400 | ~$15,000 | ~$65,400 |

**Note**: Costs are estimates based on DeepSeek published pricing ($0.14/M input, $0.28/M output for deepseek-chat; $0.55/M input, $2.19/M output for deepseek-reasoner). Actual costs may vary. Real usage should be tracked against these projections in the first week.

### Data Retention Policy

| Data Type | Retention | Storage |
|---|---|---|
| Audit logs (trace_id, user, factory, latency) | 30 days | Loki |
| Token usage (per user, per workflow) | 90 days raw, 1 year aggregated | PostgreSQL |
| User queries + LLM responses | 7 days operational, then anonymized | PostgreSQL |
| Guardrail flags | 90 days | PostgreSQL |
| MES raw_data (audit trail) | Per MES policy (typically 1 year) | PostgreSQL JSONB |
| Grafana dashboards | Indefinite (provisioned from repo) | Config files |
| Backups (PostgreSQL, Neo4j) | 30 days rolling | Object storage |

### Operations Duty Requirements

| Role | Rotation | Coverage |
|---|---|---|
| **Oncall Engineer** | Weekly, 1 person | 24/7 (SEV-1/SEV-2) |
| **Backup Oncall** | Weekly, 1 person | Escalation for SEV-1 |
| **Engineering Lead** | Always reachable | SEV-1 escalation |
| Response time SEV-1 | 15 min acknowledge, 1 hour resolve | |
| Response time SEV-2 | 30 min acknowledge, 4 hour resolve | |

### Release Window Recommendation

| Window | Time | Rationale |
|---|---|---|
| **Primary** | Tuesday 10:00 AM (factory timezone) | Full team available for 48h post-launch |
| **Secondary** | Wednesday 10:00 AM | 24h margin for prep |
| **Avoid** | Friday, weekends, holidays | Limited team availability |

### Rollback Confidence Level

| Scenario | Confidence | Recovery Time | Risk |
|---|---|---|---|
| Infrastructure rollback (Docker) | **HIGH** | <15 min | Low — compose down/up |
| Database migration rollback | **MEDIUM** | <1 hour | Medium — data integrity check required |
| Full rollback to RC-1 | **HIGH** | <30 min | Low — previous images retained |
| Data corruption recovery | **MEDIUM** | <4 hours | Medium — depends on backup recency |

**Overall rollback confidence: HIGH.** The platform uses containerized deployment with versioned Docker images. Rollback is a compose-level operation. Database schema is v1.0.0 (initial) with no migration complexity. The primary risk is data loss between last backup and incident — mitigated by continuous WAL archiving.

---

## Conditions to Remove "WITH_LIMITS" Status

| # | Condition | Owner | Timeline |
|---|---|---|---|
| 1 | DeepSeek API rate limit negotiation completed (>20 RCA concurrent) | Operations | Month 1 |
| 2 | Production load test validates 500-user capacity model | QA | Before go-live |
| 3 | Dependency CVE scan: 0 critical/high vulnerabilities | DevOps | Before go-live |
| 4 | Container image scan: 0 critical/high vulnerabilities | DevOps | Before go-live |
| 5 | All 6 disaster recovery drills pass in staging | SRE | Before go-live |
| 6 | One full week of production with no SEV-1 incidents | Operations | Month 1 |
| 7 | SSE connection scaling validated (Nginx LB + multiple instances) | DevOps | Month 1 |

When all 7 conditions are met, the platform graduates to **GA_APPROVED** (full capacity, no limits).

---

## Signatures

| Role | Name | Decision | Date | Signature |
|---|---|---|---|---|
| **Architecture Lead** | — | GA_APPROVED_WITH_LIMITS | — | — |
| **Security Lead** | — | — | — | — |
| **QA Lead** | — | — | — | — |
| **DevOps Lead** | — | — | — | — |
| **Product Owner** | — | — | — | — |

---

**This decision is the final Phase 12 deliverable. The platform is ready for production provisioning.**
