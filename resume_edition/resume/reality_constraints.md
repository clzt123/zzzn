# Reality Constraints — 技术栈真实性约束

## 核心原则

**只强调你能在面试中深入解释的技术。** 如果一个技术你只能说"用过"但不能解释原理、tradeoff、排错经验，就不要在简历中重点列出。

---

## 强烈建议突出（你应能深入讲解）

| 技术 | 需要能解释的深度 |
|------|-----------------|
| **FastAPI** | 依赖注入原理、async vs sync endpoint、middleware 栈、SSE 实现、Pydantic v2 验证 |
| **LangGraph** | StateGraph vs MessageGraph、conditional edges、checkpointing、streaming 模式、与 LangChain 的关系 |
| **SSE** | 与 WebSocket 的 tradeoff、连接管理、断线重连、浏览器限制、反向代理配置 |
| **Neo4j** | Cypher 语法、图建模原则、索引策略、与关系数据库的场景选择、多跳查询优化 |
| **RAG** | Embedding 选择、chunking 策略、检索+重排序、幻觉控制、评估指标（relevance/faithfulness） |
| **Evaluation Framework** | 多维评估设计、golden cases 管理、漂移检测、A/B 测试流程、自动化决策 |
| **Multi-tenant** | 隔离策略（DB/Row/Schema）、API Key 管理、限流策略、数据隔离验证 |
| **Docker** | 多服务编排、网络配置、volume 管理、多阶段构建、镜像优化 |
| **Prometheus/Grafana** | 指标类型（counter/gauge/histogram）、PromQL、面板设计、告警规则 |

---

## 适度提及（应能基本解释）

| 技术 | 需要能解释的深度 |
|------|-----------------|
| **Celery** | 任务队列原理、broker 选择、重试策略、beat scheduler、监控 |
| **PostgreSQL** | 索引策略、查询优化、行级安全、migration 管理 |
| **Redis** | 数据结构、缓存策略、PubSub、Sentinel HA、过期策略 |
| **Next.js** | SSR vs CSR、App Router、API Routes、React Server Components |
| **Milvus** | 向量索引类型（IVF_FLAT/IVF_PQ/HNSW）、partition key、collection schema |
| **TypeScript** | 类型系统、泛型、Zod 验证、async/await 模式 |

---

## 弱化/避免强调（除非有真实深度经验）

| 技术 | 原因 |
|------|------|
| **Kubernetes** | 深度不够容易被追问（pod 调度、网络策略、CRD、operator）。定位为"会写 deployment YAML 和基础运维"。 |
| **ArgoCD** | 面试官可能追问 GitOps 细节、多集群管理、Helm Kustomize 差异。定位为"使用 ArgoCD 做自动同步"。 |
| **联邦学习** | 不要提 — 这不是真实的。 |
| **自进化 AI** | 不要提 — 非真实需求且容易被质疑。 |
| **全球治理/文明级系统** | 不要提 — 完全不真实。 |
| **混沌工程** | 工厂场景下的混沌工程要谨慎表述 — 不会在生产环境随机杀 pod。定位为"故障模拟测试"。 |
| **大规模分布式系统** | 这个项目不是"大规模" — 不要夸大。 |

---

## 面试中的诚实策略

### 遇到不会的问题：
- "这个在我们场景中没遇到，但我的理解是..."（展示推理能力）
- "我们用的是托管服务/默认配置，没有深入调优过"（诚实设定期望）
- "如果我需要解决这个问题，我会..."（展示方法论）

### 不要：
- 编造经验（"我们做过 X 场景的优化" — 面试官追问 3 层就会露馅）
- 过度使用 buzzword（"我们实现了云原生分布式事件驱动架构" — 空洞）
- 把团队的/框架的能力说成自己的（"我实现了 K8s 调度器" — 不，你用了 K8s）

---

## 2 年经验工程师的合理定位

| 面试官期望 | 你的定位 |
|-----------|---------|
| 能独立完成 feature | 5 个 LangGraph agent 全部独立设计实现 |
| 理解架构决策 | 能解释为什么 Neo4j 而不是 PG 递归 CTE |
| 能写测试 | 1,280 单元测试，7 维度评估框架 |
| 能处理生产问题 | 自愈机制、降级策略、SSE 连接管理 |
| 有代码规范意识 | 分层架构、DI、UoW、Pydantic 验证 |
| **不会期望** | K8s 深度运维、分布式系统调优、大规模数据 pipeline |
