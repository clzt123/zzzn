# Chaos Testing

**用途:** 混沌工程测试计划、故障注入场景和韧性验证。

**Owner:** SRE Team

**原则:**
- 仅在 staging 环境执行
- 必须有可观测性覆盖
- 必须有明确的 "stop" 条件和回滚方案
- 从小范围开始，逐步扩大 blast radius

**测试场景 (P0 优先):**

| 测试 | 注入方式 | 验证 |
|------|----------|------|
| LLM Timeout | 代理延迟 60s | Circuit breaker 触发、API 返回降级响应 |
| Redis Crash | docker stop redis | 缓存 miss 不崩溃、DB 压力可控 |
| PostgreSQL Restart | docker restart postgres | 连接池重连、in-flight 请求不丢失 |
| SSE Stream Kill | kill 随机 API 进程 | 客户端重连、未丢失消息 |
| Worker Crash Loop | 频繁 kill worker | Celery 任务重试、幂等性 |
| API High Load | 200 RPS 持续 5min | Rate limiter 触发、不 OOM |
| Token Budget Exhaustion | mock API 返回 429 | 降级到备用模型、成本不超标 |

**执行频率:** P0 场景每月一次

**Verification Checklist:**
- [ ] 所有 P0 场景已定义并文档化
- [ ] Staging 环境与 production 配置一致
- [ ] Chaos 测试结果记录在 `chaos-testing/results/`
- [ ] 每次测试后更新 runbook

**待完成:**
- [ ] 搭建 chaos testing 工具集 (推荐: chaos-mesh 或 litmus)
- [ ] 自动化 chaos 测试流水线
- [ ] Game day 演练计划
