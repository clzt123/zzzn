# Security Audit

**用途:** 安全审计清单、PenTest 计划、合规检查。

**Owner:** Security Team (or Platform Architect in interim)

**审计频率:**
- 外部 PenTest: 每年
- 内部安全扫描: 每月
- 依赖漏洞扫描: 每周 (CI 自动)
- Prompt Injection Red Team: 每季度

**审计范围:**

| 领域 | 检查项 | 频率 |
|------|--------|------|
| Authentication | JWT 签名、过期策略、刷新流 | 每月 |
| Authorization | RBAC 边界、跨租户访问 | 每月 |
| API Security | Rate limiting、CORS、输入验证 | 每月 |
| Data Security | 传输加密、静态加密、PII 处理 | 每月 |
| AI Safety | Prompt injection、输出过滤、幻觉检测 | 每季度 |
| Dependency | package.json、requirements.txt 漏洞 | 每周 (CI) |
| Container | 镜像扫描、非 root 运行 | 每周 (CI) |

**Verification Checklist:**
- [ ] 最近一次外部 PenTest 报告
- [ ] 所有 HIGH/CRITICAL 漏洞已修复
- [ ] Bandit / npm audit 已集成 CI
- [ ] 敏感信息未出现在日志中
- [ ] Prompt injection Red Team 报告

**待完成:**
- [ ] 首次外部 PenTest
- [ ] Tenant Isolation PenTest
- [ ] Prompt Injection Red Team 首次执行
- [ ] 安全事件响应联系清单
