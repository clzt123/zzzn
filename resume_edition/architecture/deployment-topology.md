# Deployment Topology

## Production Infrastructure

```
                          ┌──────────────┐
                          │   Cloudflare  │
                          │  (CDN + WAF)  │
                          └──────┬───────┘
                                 │
                          ┌──────▼───────┐
                          │   Nginx LB   │
                          │  (K8s Ingress)│
                          └──────┬───────┘
                                 │
              ┌──────────────────┼──────────────────┐
              │                  │                  │
     ┌────────▼────────┐ ┌──────▼──────┐ ┌────────▼────────┐
     │  API Pods (x3)  │ │ SSE Pods (x2)│ │ Worker Pods (x4)│
     │  FastAPI/Uvicorn│ │  WebSocket   │ │  Celery Workers │
     └────────┬────────┘ └──────┬──────┘ └────────┬────────┘
              │                  │                  │
              └──────────────────┼──────────────────┘
                                 │
              ┌──────────────────┼──────────────────┐
              │                  │                  │
     ┌────────▼────────┐ ┌──────▼──────┐ ┌────────▼────────┐
     │   PostgreSQL     │ │    Neo4j    │ │    Milvus       │
     │   (Primary +     │ │  (Cluster)  │ │  (Standalone)   │
     │    Read Replica) │ │             │ │                 │
     └─────────────────┘ └─────────────┘ └─────────────────┘
                                 │
                          ┌──────▼──────┐
                          │    Redis     │
                          │  (Sentinel)  │
                          └─────────────┘
```

## Container Orchestration (Kubernetes)

| Component | Replicas | Resources | Notes |
|-----------|----------|-----------|-------|
| API Server | 3 | 2 CPU, 4Gi RAM | HPA: CPU > 70% |
| SSE Server | 2 | 1 CPU, 2Gi RAM | Sticky sessions |
| Celery Worker | 4 | 4 CPU, 8Gi RAM | LLM inference heavy |
| Celery Beat | 1 | 0.5 CPU, 1Gi RAM | Single scheduler |
| PostgreSQL | 1+1 | 4 CPU, 16Gi RAM | Primary + read replica |
| Neo4j | 3 | 4 CPU, 16Gi RAM | Causal cluster |
| Milvus | 1 | 8 CPU, 32Gi RAM | GPU-accelerated |
| Redis | 3 | 1 CPU, 4Gi RAM | Sentinel HA |

## CI/CD Pipeline

```
GitHub → GitHub Actions → Docker Build → ECR Push → ArgoCD → K8s Deploy
```

### Pipeline Stages:
1. **Lint & Type Check**: ruff, mypy, eslint
2. **Unit Tests**: pytest with 1,200+ tests, coverage > 80%
3. **Integration Tests**: Docker Compose with real databases
4. **Build**: Multi-arch Docker images (amd64, arm64)
5. **Push**: AWS ECR / Docker Hub
6. **Deploy**: ArgoCD GitOps to staging → production

## Monitoring Stack

| Tool | Purpose |
|------|---------|
| Prometheus | Metrics collection (app + infra) |
| Grafana | Dashboards (10+ panels: latency, throughput, error rate, AI confidence) |
| OpenTelemetry | Distributed tracing across all services |
| Loki | Log aggregation with structured logging |
| PagerDuty | On-call alerting for critical incidents |

## Environment Strategy

| Environment | Purpose | Deployment |
|-------------|---------|------------|
| **dev** | Local development | Docker Compose |
| **staging** | Integration testing | K8s (namespace: staging) |
| **production** | Live factory floor | K8s (namespace: production) |

## Key Operational Metrics

- **Deployment frequency**: Daily (staging), Weekly (production)
- **Mean time to recovery (MTTR)**: < 30 minutes
- **Change failure rate**: < 5%
- **API availability**: 99.9% (SLI), 99.5% (SLO)
