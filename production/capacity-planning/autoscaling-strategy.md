# Autoscaling Strategy

> Quality AI Copilot v1.0.0 | Target: Kubernetes (future) | Current: Docker Compose + manual scaling

## 1. Scaling Triggers

### API Service

| Metric | Threshold | Scale Action |
|---|---|---|
| CPU utilization | >70% sustained 5min | +1 instance |
| Memory utilization | >80% sustained 5min | +1 instance |
| Request queue depth | >50 pending | +1 instance |
| p95 latency | >2000ms sustained 3min | +2 instances |
| SSE connections per instance | >125 | +1 instance |

### Worker Service

| Metric | Threshold | Scale Action |
|---|---|---|
| Task queue depth | >100 pending | +2 workers |
| Task age (oldest) | >5min | +2 workers |
| CPU utilization | >80% sustained 5min | +1 worker |

### Nginx / Load Balancer

| Metric | Threshold | Scale Action |
|---|---|---|
| Active connections | >400 (80% of 500) | +1 Nginx instance |
| Request rate | >80 req/s | +1 Nginx instance |

## 2. Scaling Bounds

| Service | Min Instances | Max Instances | Scale Cooldown |
|---|---|---|---|
| API | 2 | 8 | 120s |
| Worker | 2 | 8 | 180s (longer — task completion) |
| Embedding | 1 | 4 | 300s (model loading) |
| Frontend | 1 | 4 | 60s |

## 3. Future Kubernetes HPA Configuration

```yaml
# api-deployment.yaml (future)
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: quality-ai-api-hpa
spec:
  minReplicas: 2
  maxReplicas: 8
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
    - type: Resource
      resource:
        name: memory
        target:
          type: Utilization
          averageUtilization: 80
    - type: Pods
      pods:
        metric:
          name: sse_connections_active
        target:
          type: AverageValue
          averageValue: "125"
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
        - type: Percent
          value: 50
          periodSeconds: 60
    scaleUp:
      stabilizationWindowSeconds: 60
      policies:
        - type: Pods
          value: 2
          periodSeconds: 60
```

## 4. Database Scaling Path

| Phase | PostgreSQL | Neo4j | Milvus | Redis |
|---|---|---|---|---|
| Phase 1 (current) | Single instance | Single instance | Single node | Single instance |
| Phase 2 (500 users) | Primary + Read Replica | Page cache tuning | 2-node cluster | Sentinel HA |
| Phase 3 (1000 users) | Primary + 2 Replicas + pgBouncer | Memory upgrade (64GB) | 4-node cluster | Cluster sharding |
| Phase 4 (multi-factory) | Per-factory DB (logical) | Per-factory subgraph | Per-factory partition | Per-factory prefix |

## 5. Cost-Based Scaling Decisions

| Scenario | Monthly Infrastructure | Monthly LLM | Total |
|---|---|---|---|
| 100 users (min) | ~$2,000 | ~$2,500 | ~$4,500 |
| 500 users (target) | ~$5,000 | ~$12,600 | ~$17,600 |
| 1000 users (growth) | ~$12,000 | ~$25,200 | ~$37,200 |
| 4 factories × 500 users | ~$15,000 | ~$50,400 | ~$65,400 |

## 6. Scaling Runbook

### Scale Up API
```bash
docker-compose -f production/staging/docker-compose.staging.yml up -d --scale api=4
```

### Scale Up Workers
```bash
docker-compose -f production/staging/docker-compose.staging.yml up -d --scale worker=4
```

### Verify Scaling
```bash
# Check instance count
docker-compose ps | grep api | wc -l

# Check SSE connection distribution
curl -s http://localhost:9090/api/v1/query?query=sse_connections_active | jq
```
