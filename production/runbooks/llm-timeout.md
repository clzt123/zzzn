# Runbook: LLM Timeout / Degradation

**Severity:** P1
**Owner:** AI Platform Team
**MTTR Target:** < 30 min

## 触发条件

- Prometheus alert: `RCAHighLatency` (p95 > 30000ms)
- Prometheus alert: `RCAHighFailureRate` (> 10%)
- Prometheus alert: `HighTokenCost` (daily budget > 80%)
- User report: "AI 响应很慢" 或 "AI 不回复"

## 诊断步骤

### 1. 检查 DeepSeek API 状态

```bash
# Test API connectivity
curl -s https://api.deepseek.com/v1/models \
  -H "Authorization: Bearer $DEEPSEEK_API_KEY" | jq '.'

# Check rate limit headers from last request (in app logs)
docker logs quality-api --since 5m 2>&1 | grep "429\|rate_limit"
```

**预期:** 返回 model list，200 OK。429 = rate limited

### 2. 检查模型路由配置

```python
# In Python shell inside the container
docker exec -it quality-api python -c "
from services.model_router import ModelRouter
from configs.settings import settings
print(f'Reasoner: {settings.model.REASONER_MODEL}')
print(f'Chat: {settings.model.CHAT_MODEL}')
print(f'Timeout: {settings.model.LLM_TIMEOUT_SECONDS}s')
"
```

### 3. 检查 token 使用量

```bash
# Check cost tracker in logs
docker logs quality-api --since 30m 2>&1 | grep "CostTracker" | tail -10
```

## 恢复步骤

### 方案 A: 降级到备用模型

```bash
# 切换到 deepseek-chat (更快但推理能力弱)
export LLM_REASONER_MODEL=deepseek-chat
export LLM_CHAT_MODEL=deepseek-chat
docker-compose -f infra/docker-compose.yml up -d api
```

### 方案 B: 降低超时时间

```bash
# 缩短超时，快速失败而非长时间挂起
export LLM_TIMEOUT_SECONDS=30
docker-compose -f infra/docker-compose.yml up -d api
```

### 方案 C: 熔断

```bash
# 如果 DeepSeek 完全不可用，启用无 LLM 安全模式
# API 返回 "Service temporarily degraded" 但系统不崩溃
export LLM_CIRCUIT_BREAKER_ENABLED=true
docker-compose -f infra/docker-compose.yml up -d api
```

## 回滚

```bash
# 恢复默认配置
unset LLM_REASONER_MODEL LLM_CHAT_MODEL LLM_TIMEOUT_SECONDS
docker-compose -f infra/docker-compose.yml up -d api
```

## 验证恢复

```bash
# 发送测试 RCA 请求
curl -s -X POST http://localhost:8000/api/v1/rca/analyze \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"defect_code":"D-999","symptom":"test symptom for recovery verification"}' \
  | jq '.analysis_id'
```

**预期:** 返回 analysis_id 且 latency < 30s

## Post-Incident

- [ ] 记录模型故障持续时间和影响范围
- [ ] 检查 token cost 是否异常
- [ ] 如果频繁超时，考虑增加 circuit breaker 自动化
