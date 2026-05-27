# Runbooks

**用途:** 常见故障场景的标准化恢复流程。每个 runbook 必须经过演练验证。

**Owner:** SRE Team (primary), Backend Lead (secondary)

**触发条件:** 监控告警触发 → 对应 runbook 启动

**Escalation Path:**
1. L1: 值班工程师 (15min 响应) → 执行 runbook
2. L2: SRE Lead (30min 无恢复则升级)
3. L3: Platform Architect (60min 无恢复则升级)

**Recovery Target:** MTTR < 15min for P0, < 60min for P1

**Verification Checklist:**
- [ ] Runbook 每季度演练一次
- [ ] 每次事故后 48h 内更新 runbook
- [ ] 所有命令可直接复制执行，无占位符
- [ ] 每个步骤有预期输出和回滚指令
