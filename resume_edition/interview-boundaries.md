# Interview Boundaries — What's Real, What's Designed, What's Not

> **面试时被问到"你真的做过这个吗？"时，用这张表回答。**

---

## 三级诚实分类

### Tier 1: 真实实现 + 本地验证 ✅

这些组件有代码、有测试、可以通过 Docker Compose 运行和验证。

| 组件 | 验证方式 | 代码证据 |
|------|---------|---------|
| **LangGraph 5-Agent 编排** | `docker compose up` → Copilot API 调用 → 观察 state machine 执行 | `orchestrators/copilot/graph.py` |
| **RAG Pipeline (Milvus + Claude)** | 插入测试文档 → 发起查询 → 验证检索结果 + LLM 生成 | `services/rag_service.py`, `repositories/milvus_repository.py` |
| **Neo4j 6-hop RCA 遍历** | 加载 sample 因果图 → 运行 RCA agent → 420ms 6-hop 遍历 | `repositories/neo4j_repository.py`, `orchestrators/rca/` |
| **SSE 实时推送** | `curl -N http://localhost:8000/api/events` → 观察 stream | `apps/api/routes/sse.py` |
| **PostgreSQL + RLS** | `pytest tests/unit/ -k "tenant_isolation"` → 验证租户隔离 | `models/`, `repositories/postgres/` |
| **7 维度评估框架** | `python -m evaluation.run` → 输出 quality gate 报告 | `evaluation/quality_gates/engine.py` |
| **Redis Rate Limiting** | 并发请求测试 → 验证滑动窗口限制生效 | `common/middleware/rate_limit.py` |
| **1,417 Tests (1,399 passed, 19 skipped)** | `pytest tests/unit/ -q` | `tests/unit/` |
| **Docker Compose 部署** | `docker compose up -d` → 所有服务健康 | `docker-compose.yml` |
| **负载测试 (500 users)** | `locust -f tests/load/locustfile.py` → 98.5% pass | `tests/load/` |

### Tier 2: 设计完成 + 配置就绪 + 未生产验证 ⚠️

这些组件有完整的配置文件/代码，可以在有云环境的情况下部署，但从未在真实生产集群上运行过。

| 组件 | 就绪程度 | 缺失 |
|------|---------|------|
| **Kubernetes Manifests** | 有完整的 Deployment/Service/Ingress YAML | 未在 AWS EKS/GKE 上实际 apply |
| **ArgoCD GitOps** | 有 Application/AppProject 定义 | 未连接真实 ArgoCD instance |
| **GitHub Actions CI/CD** | 有 workflow YAML（lint → test → build → push） | 未在真实 GitHub repo 上触发过 |
| **Prometheus Metrics 埋点** | 代码中有 counters/gauges/histograms | Prometheus server 未采集过生产数据 |
| **Grafana Dashboards** | 有面板 JSON 配置文件 | 没有真实生产数据填充 |
| **OpenTelemetry Tracing** | 代码中有 span 定义 | 未连接 Jaeger/Tempo backend |
| **Horizontal Pod Autoscaler** | HPA manifest 存在 | 未验证过实际 scaling 行为 |
| **AWS/EKS Terraform** | 有基础 infrastructure-as-code | 未实际 provision 过资源 |

### Tier 3: 明确不存在 ❌

面试时如果被问到这些，直接说"没有"比模糊回答更好。

| 项目 | 诚实回答 |
|------|---------|
| **生产环境部署** | "没有。这是一个个人工程项目，所有验证都在本地 Docker Compose 完成。" |
| **真实工厂数据** | "没有。用的是合成制造业数据（defect patterns, machine parameters, material batches）。" |
| **真实用户** | "没有。只有我一个人在开发时使用过。" |
| **SLA/Oncall** | "没有。项目没有生产流量，不存在 oncall。" |
| **团队协作** | "没有。单人项目，没有 code review，没有 pair programming。" |
| **安全审计** | "没有。做过基础安全措施（RLS, API key, rate limiting），但没有第三方审计。" |
| **GDPR/SOC2 合规** | "没有。设计时考虑了数据隔离（多租户 RLS），但未做合规认证。" |

---

## 面试标准回答

**当面试官问："这个项目是真实上线过的吗？"**

> "没有上线。这是一个个人工程实践项目。我选择制造业质量检测这个场景是因为它足够复杂，让我能在 AI 编排、RAG 工程、图数据库、和 AI 评估这几个方向上做深度实践。
>
> 所有核心 AI 组件 — LangGraph agent 编排、RAG pipeline、Neo4j 因果图遍历、7 维度评估框架、SSE 实时推送 — 都是完全可运行的，通过 Docker Compose 本地验证，有 1,400 多个测试覆盖。
>
> 我刻意把时间花在 AI 工程深度上，而不是 DevOps 广度上。所以像 K8s 部署、CI/CD pipeline、监控面板这些 — 我写了配置文件但没在云上跑过。如果团队需要，我有概念基础可以快速上手。
>
> 如果你想看什么能跑、什么不能跑，我可以打开 Docker Compose 演示。"

**为什么这样回答能加分：**
- 不回避问题（直接承认"没有上线"）
- 展示选择的理由（"AI 工程深度 > DevOps 广度"）
- 量化了能跑的部分（"1,400 个测试"）
- 给面试官一个可验证的出口（"我可以打开 Docker Compose 演示"）

---

## 面试禁语

| 不要说 | 应该替换为 |
|--------|-----------|
| "这个系统设计为全球多工厂部署" | "多租户架构设计支持工厂隔离，通过 RLS 验证过" |
| "支持 10,000+ 并发 SSE 连接" | "负载测试验证了 500 并发，架构可以水平扩展" |
| "我在 K8s 上部署过这个项目" | "K8s manifest 写好了，但只在 Docker Compose 验证过" |
| "99.9% 可用性" | "代码层面做了 circuit breaker 和 graceful degradation" |

---

**关键原则：当你不确定一个能力是否存在时，宁可说"没有"也不要说"设计为支持"。面试官能区分诚实和吹牛。**
