# SLA / SLO

**用途:** 服务等级协议、SLO 定义和月度合规报告。

**Owner:** Platform Architect + Product Manager

**SLO 定义 (v1):**

| 服务 | SLO | 测量窗口 |
|------|-----|----------|
| API Availability | 99.9% | 30 days |
| API Latency (p95) | < 2000ms | 30 days |
| RCA Latency (p95) | < 30000ms | 30 days |
| SSE Time-to-First-Token | < 3000ms | 30 days |
| Copilot Availability | 99.5% | 30 days |
| Worker Task Processing | < 60s (p95) | 30 days |

**Error Budget (30 day window):**
- 99.9% availability = 43min downtime/month
- 99.5% availability = 216min downtime/month

**月度报告要求:**
- [ ] 实际 uptime vs target
- [ ] Error budget 消耗情况
- [ ] 超限事件的 root cause
- [ ] 改进措施跟踪

**Verification Checklist:**
- [ ] Grafana dashboard 实时显示 SLO 合规状态
- [ ] Error budget burn rate alert 已配置
- [ ] 月度 SLO 报告已自动生成

**待完成:**
- [ ] 细化每个 API endpoint 的 SLO
- [ ] 定义 SLO breach 的正式响应流程
- [ ] 客户 SLA 合同模板
