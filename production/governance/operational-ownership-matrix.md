# Operational Ownership Matrix

> Quality AI Copilot v1.0.0 | Effective: 2026-05-27

## Service Ownership

| Service | Primary Owner | Secondary Owner | Escalation |
|---|---|---|---|
| API (FastAPI) | Backend Team | DevOps | Engineering Lead |
| Worker (Celery) | Backend Team | DevOps | Engineering Lead |
| Frontend (Next.js) | Frontend Team | Backend Team | Engineering Lead |
| PostgreSQL | DevOps | Backend Team | DBA |
| Neo4j | Backend Team | DevOps | Graph SME |
| Milvus | ML/AI Team | DevOps | Vector DB SME |
| Redis | DevOps | Backend Team | — |
| Nginx | DevOps | Backend Team | Network SME |
| Prometheus + Grafana | DevOps | Backend Team | SRE |
| Loki | DevOps | Backend Team | SRE |
| Jaeger | DevOps | Backend Team | SRE |
| DeepSeek API | Backend Team (integration) | — | DeepSeek Support |
| Foxconn MES Adapter | Backend Team | Integration Team | Foxconn IT |

## Role Definitions

| Role | Responsibilities | Oncall Rotation |
|---|---|---|
| **Backend Team** | API, Workers, Orchestrator, MES adapters | Weekly, 1 engineer |
| **Frontend Team** | Next.js, SSE client, UI components | Bi-weekly, 1 engineer |
| **ML/AI Team** | Embeddings, RAG, prompt engineering, model eval | Bi-weekly, 1 engineer |
| **DevOps** | Infrastructure, CI/CD, monitoring, backups | Weekly, 1 engineer |
| **SRE** (future) | SLO monitoring, capacity planning, incident response | Weekly, 1 engineer |

## Communication Channels

| Channel | Purpose |
|---|---|
| `#quality-ai-eng` | Daily engineering discussion |
| `#quality-ai-alerts` | Automated alerts from Prometheus |
| `#quality-ai-incident-<id>` | Per-incident war room |
| `#quality-ai-release` | Release announcements and coordination |

## Oncall Responsibilities

1. **Monitor**: Check alert channels and Grafana dashboards
2. **Triage**: Classify incoming incidents per [incident-classification-matrix.md](incident-classification-matrix.md)
3. **Respond**: Acknowledge within response time for severity
4. **Escalate**: If unable to resolve within target time
5. **Handoff**: Document all incidents and handoff status to next shift

## Escalation Contacts

| Level | Name | Role | Contact |
|---|---|---|---|
| L1 | — | Oncall Engineer | Slack / PagerDuty |
| L2 | — | Engineering Lead | Phone |
| L3 | — | VP Engineering | Phone |
