# Runbook: SSE Stream Stall

**Severity:** P1
**Owner:** AI Platform Team
**MTTR Target:** < 10 min

## 触发条件

- User report: "Copilot 回复卡住不动"
- SSE connection open but no `copilot.delta.v1` events for > 30s
- Frontend `isStreaming` stuck at `true` without content

## 诊断步骤

### 1. 检查活跃 SSE 连接数

```bash
# Nginx 活跃连接
curl -s http://localhost:8080/nginx_status | grep "Active"

# 应用层 SSE 连接
docker logs quality-api --since 1m 2>&1 | grep "chat/stream" | wc -l
```

### 2. 检查 LLM 调用状态

```bash
# 查找长时间运行的 LLM 调用
docker logs quality-api --since 5m 2>&1 | grep -E "LLM|model_router" | tail -20
```

### 3. 检查 Nginx 代理配置

```bash
# 验证 SSE 相关配置
docker exec quality-nginx nginx -T 2>&1 | grep -A 5 "chat/stream"
```

确保已配置：
```
proxy_buffering off;
proxy_cache off;
proxy_read_timeout 300s;
```

## 恢复步骤

### 方案 A: 前端重连

前端 SSE client 已内置 AbortController。
用户手动刷新页面即可重连。

### 方案 B: 清理僵尸连接

```bash
# 重启 Nginx（影响最小）
docker-compose -f infra/docker-compose.yml restart nginx
```

### 方案 C: 清理 API 僵尸连接

```bash
# ⚠️ 会断开所有活跃 SSE 连接
docker-compose -f infra/docker-compose.yml restart api
```

## 预防措施

- [ ] Nginx `proxy_read_timeout` ≥ 300s
- [ ] SSE client 实现了 60s heartbeat 超时重连
- [ ] LangGraph `astream_events` 有超时中断
- [ ] LLM 调用有 `timeout_ms` 配置

## 验证恢复

```bash
# 发送新的 SSE 请求
curl -N -X POST http://localhost:8000/api/v1/copilot/chat/stream \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message":"test"}' 2>&1 | head -5
```

**预期:** 立即收到 `data:` 开头的行

## Post-Incident

- [ ] 分析是 LLM 慢还是架构层卡住
- [ ] 如果频繁发生，增加 heartbeat Ping 事件
