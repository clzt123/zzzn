# Runbook: Kafka Backpressure

**Severity:** P1
**Owner:** Data Platform Team
**MTTR Target:** < 30 min

## 触发条件

- Consumer lag > 10,000 for > 5min
- Prometheus: `kafka_consumer_lag` alert fires
- Event handler logs show processing delays
- Worker tasks queued but not executing

## 诊断步骤

### 1. 检查 consumer lag

```bash
docker exec quality-kafka kafka-consumer-groups \
  --bootstrap-server localhost:9092 \
  --group quality-copilot \
  --describe
```

### 2. 检查 broker 状态

```bash
docker exec quality-kafka kafka-broker-api-versions \
  --bootstrap-server localhost:9092 | head -5
```

### 3. 检查 worker 状态

```bash
docker ps --filter name=quality-worker --format "{{.Status}}"
docker logs quality-worker --since 5m 2>&1 | grep -E "ERROR|WARN" | tail -20
```

## 恢复步骤

### 方案 A: 扩容 worker

```bash
docker-compose -f infra/docker-compose.yml up -d --scale worker=3
```

### 方案 B: 暂停非关键事件

需在代码中切换，然后重启 worker：
```bash
# 仅消费 P0 事件 (defect_detected, risk_alert)
export EVENT_PRIORITY_FILTER=P0
docker-compose -f infra/docker-compose.yml up -d worker
```

### 方案 C: 重置 consumer offset（仅当消息可丢弃）

```bash
# 跳到最新消息（丢弃积压）
docker exec quality-kafka kafka-consumer-groups \
  --bootstrap-server localhost:9092 \
  --group quality-copilot \
  --topic quality_events \
  --reset-offsets --to-latest --execute
```

⚠️ **警告：** 此操作会丢失未处理的事件，仅在确认可丢弃时使用。

## 验证恢复

```bash
# Consumer lag 应回落到 < 1000
docker exec quality-kafka kafka-consumer-groups \
  --bootstrap-server localhost:9092 \
  --group quality-copilot \
  --describe | tail -1 | awk '{print "Lag: " $6}'
```

## Post-Incident

- [ ] 分析积压根因：突发峰值 or 慢消费者？
- [ ] 如果频繁积压，考虑 partition 扩容
- [ ] 确认没有事件丢失
