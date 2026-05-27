# Runbook: Redis Failure

**Severity:** P1
**Owner:** SRE Team
**MTTR Target:** < 15 min

## 触发条件

- Prometheus alert: Redis exporter metrics unreachable
- Application log: `ConnectionRefusedError` or `ConnectionError` with Redis host
- Elevated latency on endpoints using cache (copilot/chat, RCA history)

## 诊断步骤

### 1. 检查 Redis 进程

```bash
docker ps --filter name=quality-redis --format "{{.Status}}"
docker exec quality-redis redis-cli PING
```

### 2. 检查内存

```bash
docker exec quality-redis redis-cli INFO memory | grep used_memory_human
docker exec quality-redis redis-cli INFO stats | grep evicted_keys
```

**关键指标:** evicted_keys > 0 = 内存不足，需要扩容或清理

### 3. 检查连接数

```bash
docker exec quality-redis redis-cli INFO clients | grep connected_clients
docker exec quality-redis redis-cli CLIENT LIST | wc -l
```

## 恢复步骤

### 方案 A: 重启 Redis

```bash
docker-compose -f infra/docker-compose.yml restart redis
sleep 3
docker exec quality-redis redis-cli PING
```

### 方案 B: 清理内存（如果 OOM）

```bash
# 驱逐过期 key
docker exec quality-redis redis-cli MEMORY DOCTOR

# 仅保留最近 1000 条缓存
# (需要根据实际 key pattern 调整)
```

### 方案 C: 应用层降级

应用已设计为 Redis 不可用时自动降级：
- 缓存 miss 不报错，直接查数据库
- Token bucket 回退到内存

无需额外操作，但需监控数据库压力。

## 验证恢复

```bash
docker exec quality-redis redis-cli PING              # 预期: PONG
docker exec quality-redis redis-cli INFO stats | grep uptime_in_seconds
curl -s http://localhost:8000/health | jq '.status'   # 预期: "ok"
```

## Post-Incident

- [ ] 检查 evicted_keys 趋势 — 是否需要扩容
- [ ] 如果频繁 OOM，调整 maxmemory-policy
- [ ] 考虑启用 Redis Sentinel 或 Cluster
