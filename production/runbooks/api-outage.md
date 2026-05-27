# Runbook: API Outage

**Severity:** P0
**Owner:** SRE Team
**MTTR Target:** < 15 min

## 触发条件

- Prometheus alert: `APIHighErrorRate` (5xx > 5% for 5min)
- Prometheus alert: `APIDown` (health check fails 3 consecutive times)
- Grafana dashboard: latency p99 > 5000ms sustained for 10min

## 诊断步骤

### 1. 确认故障范围

```bash
# Check health endpoint
curl -s http://localhost:8000/health | jq .

# Check recent errors via logs (last 5 min)
docker logs quality-api --since 5m 2>&1 | grep -E "ERROR|CRITICAL" | tail -20

# Check container status
docker ps --filter name=quality-api --format "{{.Status}}"
```

**预期:** `{"status": "ok", "version": "1.0.0"}` — 如果不是，继续

### 2. 检查上游依赖

```bash
# PostgreSQL
docker exec quality-postgres pg_isready -U quality

# Redis
docker exec quality-redis redis-cli PING

# Neo4j
curl -s http://localhost:7474 | jq .

# Milvus
curl -s http://localhost:19530/healthz
```

**回滚:** 如果任一依赖不可用，先恢复该依赖

### 3. 检查资源

```bash
# Memory / CPU
docker stats --no-stream --format "{{.Name}}: CPU={{.CPUPerc}} MEM={{.MemUsage}}" \
  $(docker ps --filter name=quality- -q)

# Disk
df -h /var/lib/docker
```

### 4. 快速恢复

```bash
# 重启 API (保留日志)
docker-compose -f infra/docker-compose.yml restart api

# 如果重启失败，回滚到上一个已知良好版本
docker-compose -f infra/docker-compose.yml up -d api
```

## 回滚方案

```bash
# 切回到上一个部署版本
git log --oneline -5
# 记下上一个 stable tag
docker-compose -f infra/docker-compose.yml up -d api  # 会使用当前镜像
```

## 验证恢复

```bash
# Health check
curl -s http://localhost:8000/health | jq '.status'  # 预期: "ok"

# Smoke test: login
curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}' | jq '.access_token'

# Smoke test: RCA
TOKEN=$(curl -s -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}' | jq -r '.access_token')
curl -s http://localhost:8000/api/v1/rca/history \
  -H "Authorization: Bearer $TOKEN" | jq '.'
```

## Post-Incident

- [ ] 记录事故时间线 (start → detect → diagnose → recover)
- [ ] 更新本 runbook（如有遗漏步骤）
- [ ] 如果 MTTR 超标，触发 incident review
