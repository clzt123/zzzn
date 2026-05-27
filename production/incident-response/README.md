# Incident Response

**用途:** 事故响应流程、通讯模板、事后复盘 (postmortem) 模板。

**Owner:** SRE Lead + Platform Architect

**触发条件:** P0/P1 事故发生时，按此流程响应。

**流程:**

1. **Detect** — 监控告警或用户报告
2. **Acknowledge** — 值班工程师 5min 内确认
3. **Triage** — 判定严重程度 (P0/P1/P2)
4. **Mitigate** — 执行对应 runbook，先恢复服务再找根因
5. **Communicate** — 每 30min 向 stakeholders 同步状态
6. **Resolve** — 服务恢复，关闭告警
7. **Postmortem** — 48h 内完成复盘，产出 action items

**Recovery Target:**
- P0: MTTR < 15min
- P1: MTTR < 60min
- P2: Next business day

**Verification Checklist:**
- [ ] 值班轮换表已更新
- [ ] Escalation 通讯录已验证
- [ ] Postmortem 模板已就绪
- [ ] 所有 P0 runbook 已演练

**Postmortem 模板:** `incident-response/postmortem-template.md`
