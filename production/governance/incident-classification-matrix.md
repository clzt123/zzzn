# Incident Classification Matrix

> Quality AI Copilot v1.0.0 | Effective: 2026-05-27

## Severity Levels

### SEV-1: Critical — Production Down

**Definition**: Core service unavailable to all users. Data loss or corruption.

| Symptom | Example |
|---|---|
| API returns 5xx for all requests | All factories cannot access copilot |
| Database corruption | Data loss detected in PostgreSQL or Neo4j |
| Cross-tenant data leakage | User from factory A sees factory B's data |
| SSE stream global failure | All copilot chat connections broken |

**Response**: Immediate page to oncall. War room within 15 minutes. Status update every 30 minutes.

**Resolution target**: ≤1 hour.

### SEV-2: Major — Feature Degraded

**Definition**: Critical feature unavailable or severely degraded. Affects >50% of users.

| Symptom | Example |
|---|---|
| RCA analysis failing | All RCA requests timeout |
| SSE TTFB >10s | Streams established but unusably slow |
| MES adapter circuit breaker open | No MES data retrievable |
| DeepSeek API returning persistent 5xx | LLM unavailable for all workflows |

**Response**: Page to oncall. Investigation within 30 minutes. Status update every 1 hour.

**Resolution target**: ≤4 hours.

### SEV-3: Minor — Partial Impact

**Definition**: Non-critical feature affected. Affects <50% of users.

| Symptom | Example |
|---|---|
| Report generation slow | 8D reports taking >60s |
| RAG retrieval latency spike | Search >500ms p95 |
| Single factory affected | Zhengzhou factory cannot connect |
| Redis cache miss spike | Cache emptied, all reads hitting primary |

**Response**: Ticket created. Investigation within 4 hours. Status update every 24 hours.

**Resolution target**: ≤24 hours.

### SEV-4: Cosmetic — No User Impact

**Definition**: Non-functional issue. Monitoring alert fired but no user impact.

| Symptom | Example |
|---|---|
| Deprecated warning in logs | Python deprecation warnings |
| Grafana dashboard not rendering | No impact on running services |
| Development environment issue | Only affects dev, not staging/prod |

**Response**: Ticket created. Addressed in next sprint.

**Resolution target**: Next sprint.

## Escalation Path

```
SEV-1: Oncall Engineer → Engineering Lead → VP Engineering
SEV-2: Oncall Engineer → Engineering Lead
SEV-3: Oncall Engineer (within business hours)
SEV-4: Sprint backlog
```

## Incident Response Checklist

- [ ] Acknowledge alert within response time
- [ ] Classify severity
- [ ] Open incident channel (#quality-ai-incident-<id>)
- [ ] Assign incident commander
- [ ] Start incident timer
- [ ] Post initial status update
- [ ] Investigate → Mitigate → Resolve → Postmortem
