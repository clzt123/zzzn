# Day 1 Monitoring — Post Go-Live

> Quality AI Copilot v1.0.0 | 24 hours post-launch | For: Operations + Engineering

## Key Metrics to Watch

### Golden Signals (every hour)

| Signal | Dashboard | Healthy | Warning | Critical |
|---|---|---|---|---|
| API Error Rate | API Latency | <0.1% | 0.1-1% | >1% |
| API p95 Latency | API Latency | <2000ms | 2000-3000ms | >3000ms |
| SSE TTFB p95 | SSE Connections | <3000ms | 3000-4000ms | >4000ms |
| SSE Connections | SSE Connections | <400 | 400-500 | >500 |
| RCA p95 Latency | API Latency | <30000ms | 30000-40000ms | >40000ms |

### Hourly Checklist

#### Hour 1
- [ ] All services healthy: `docker-compose ps`
- [ ] Health endpoint: `curl https://api.quality-ai.example.com/health` → 200
- [ ] First real user traffic observed in Grafana
- [ ] No error spikes

#### Hour 2
- [ ] Error rate trending flat or down
- [ ] p95 latency within SLO
- [ ] DeepSeek API responding normally
- [ ] MES health check green

#### Hour 4
- [ ] Run smoke tests
- [ ] Compare token costs against benchmark ($3.50/hr projected)
- [ ] Check disk usage on all volumes
- [ ] Verify backup completed successfully

#### Hour 8
- [ ] Full monitoring review
- [ ] Check Loki for ERROR patterns
- [ ] Review Jaeger for latency outliers
- [ ] MES adapter: no circuit breaker events

#### Hour 12
- [ ] Mid-day cost check (cumulative token spend)
- [ ] SSE reconnection rate within bounds
- [ ] Database connection pool within limits
- [ ] Memory trending (any leaks?)

#### Hour 24
- [ ] 24h summary:
  - Total API requests served
  - Total SSE streams served
  - Total RCA analyses completed
  - Total token cost
  - Peak concurrent users
  - Peak SSE connections
- [ ] Compare against projections from capacity model

### Alert Rules

| Alert | Threshold | Action |
|---|---|---|
| High Error Rate | >1% for 5min | Page oncall |
| High Latency | p95 >3000ms for 5min | Page oncall |
| SSE Connection Ceiling | >450 connections | Warn → investigate |
| Circuit Breaker Open | Any MES adapter | Page oncall |
| DeepSeek API Unavailable | >50% errors for 2min | Page oncall + switch to fallback |
| Disk Space Low | <20% free | Warn → expand volume |

### Rollback Decision Threshold

Initiate rollback if:
1. Error rate >2% sustained for 5 minutes
2. Any tenant isolation breach
3. Data corruption detected
4. Unable to resolve SEV-1 within 1 hour

See [rollback.md](../go-live/rollback.md).
