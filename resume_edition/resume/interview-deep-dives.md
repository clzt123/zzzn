# Interview Deep Dives — Top 20 Questions

## 架构设计

### 1. 为什么用 LangGraph 而不是自己写状态机？

LangGraph 提供了三个关键能力：**conditional edges**（根据 Agent 输出质量动态路由）、**checkpointing**（状态持久化，Agent 崩溃后可恢复）、**streaming**（原生支持 SSE 推送中间状态）。手写状态机也能实现，但 LangGraph 的图拓扑声明式定义让 5 个 Agent 的协调逻辑更清晰，而且社区生态（LangSmith tracing）减少了调试成本。代价是抽象泄漏 — 复杂条件边界的调试仍然需要深入 LangGraph 内部。

### 2. 为什么选 Neo4j 而不是在 PostgreSQL 里做递归 CTE？

RCA 需要 6-hop 因果链遍历，递归 CTE 在 5 跳以上性能会急剧下降（缺少图索引优化）。Neo4j 的原生图存储 + 节点嵌入索引让 6-hop 遍历稳定在 420ms 以内。另一个原因是因果图的 schema 会频繁变化（新增节点类型、关系类型），图数据库的 schema-flexible 特性比关系数据库的 migration 更适合这个场景。

### 3. 5 个 Agent 之间如何协调？冲突怎么解决？

使用 **Constitutional AI Governance** 框架。每个 Agent 有定义的边界（boundary enforcement），不能越界操作其他 Agent 的资源。当 Agent 输出冲突时（如 Copilot 判断为 A 类缺陷但 Risk Agent 评分较低），走协商协议：投票 + 加权置信度，无法自动解决的升级到人工审批。所有决策都有 cryptographically hashed audit trail。

### 4. 为什么需要 evaluation framework？不是看看准确率就行？

只看准确率不够。我们监控 7 个维度因为 AI 系统的退化是多方位的：embedding drift 会让 RAG 相关性下降（用户感觉"答非所问"），prompt drift 会让输出格式变化（下游解析失败），safety 退化会产生危险建议。每日自动评估 + 阈值告警让我们在用户感知问题之前修复。实际跑出了 2 次 embedding drift 预警。

## RAG & AI

### 5. RAG 如何防止幻觉？

三层防护：1) Input Guard — 验证用户输入不包含 prompt injection；2) RAG context quality check — Milvus 返回的 top-k 结果必须满足相似度阈值（< 0.5 的不使用）；3) Output Guard — 验证 LLM 输出中的事实声明可以在检索到的上下文中找到支撑，找不到的标记为"低置信度"触发人工审核。

### 6. 向量数据库为什么选 Milvus 而不是 Pinecone/Weaviate？

自托管需求 — 工厂数据不能上云。Milvus 是 CNCF 毕业项目，支持 GPU 加速索引（IVF_FLAT + PQ），在 1M+ 向量的规模下 180ms 返回 top-10。Pinecone 是 SaaS only（数据合规问题），Weaviate 的图索引对我们场景 overkill（已经有 Neo4j 做图了）。

### 7. 如何做 prompt 版本管理和 A/B 测试？

所有 prompt 模板存储在 `orchestrators/prompts/` 目录的 YAML 文件中，版本号在文件名（如 `copilot_classify_v2.3.yaml`）。评估框架的 golden cases（500 个标注样本）每天对每个 prompt 版本跑评估，对比准确率/relevance。新 prompt 需要在 staging 环境连续 3 天优于当前版本才能上线。

### 8. LLM 延迟不稳定怎么处理？

Claude API 的 p95 延迟可能在 3-8s 波动。我们的策略：1) Celery 异步任务 + 重试（exponential backoff）；2) 对高频相似查询做 Redis 缓存（SHA-256 hash of input → cached result, TTL 1h）；3) 降级策略 — 如果 LLM 超时，回退到规则引擎（基于历史规则的快速分类）。

## 系统设计

### 9. 如何做 Multi-tenant 隔离？

三层隔离：1) API Key → tenant_id 映射（Redis 缓存，减少 DB 查询）；2) PostgreSQL 行级安全策略（`tenant_id = current_setting('app.tenant_id')`）；3) Milvus 的 Partition Key 按 tenant_id 分区。关键设计决策：每个 tenant 不单独建表/建库，避免 connection pool 膨胀。

### 10. SSE 如何防止连接泄漏？

三个机制：1) 客户端断开时 FastAPI 的 `request.is_disconnected` 检测 + 协程取消；2) 服务端 5 分钟心跳（如果客户端无响应则主动关闭）；3) 连接池上限（单 worker 最多 200 连接），超限返回 503 + Retry-After header。Grafana 监控 active_sse_connections 指标。

### 11. 为什么分 API Server 和 Celery Worker 两层？

API Server（FastAPI + Uvicorn）处理同步请求（CRUD、简单查询），保持低延迟。Celery Worker 处理 LLM 调用、报告生成等长任务（3-10s），避免阻塞 event loop。两层通过 Redis 解耦 — API 发布任务到队列，Worker 消费完成后写结果到 Redis/PostgreSQL，前端通过 SSE 或轮询获取结果。

### 12. 数据库为什么用三个（PG + Neo4j + Milvus）？维护成本不高吗？

每个数据库解决一个特定问题：PG = 结构化业务数据（质量记录、用户、配置），Neo4j = 因果图（RCA 遍历），Milvus = 向量搜索（RAG 相似缺陷匹配）。确实增加了运维复杂度，但各司其职避免了"一个数据库打天下"的性能折衷。Docker Compose 一键启动本地开发环境，生产用 K8s StatefulSet + PVC。

## 工程质量

### 13. 测试策略是什么？

分层测试：单元测试（domain/services/tools 的业务逻辑，1,280 个）、集成测试 （MES adapter 的真实 HTTP mock）、评估测试（golden cases 的端到端准确率验证）。不追求 100% 覆盖率，但核心路径（API → Orchestrator → Tool → Response）必须覆盖。

### 14. CI/CD 流程是怎样的？

GitHub Actions: PR → ruff/mypy/eslint → pytest → Docker build → push to ECR。合并到 main 后 ArgoCD 自动同步到 staging。Production 部署需要手动 approval + 金丝雀发布（10% → 50% → 100% traffic）。回滚：ArgoCD 一键回滚到上一个已知良好的 commit。

### 15. 如何做可观测性？

三层：1) Metrics — Prometheus 采集 API 延迟/吞吐/错误率 + AI 置信度分布，Grafana 10+ panel dashboard；2) Tracing — OpenTelemetry span 覆盖 API → Orchestrator → LLM call → DB query 全链路；3) Logging — structlog 结构化日志 + 请求级 correlation_id 贯穿所有层，Loki 聚合查询。

### 16. Self-healing 具体做了什么？

三个自动修复机制：1) API 错误率 > 5% → 自动触发 K8s pod restart（通过 Prometheus alert → webhook → K8s API）；2) Milvus 索引文件损坏 → 检测到查询延迟异常后自动触发从 PostgreSQL 重建索引；3) Redis 连接池耗尽 → 断路器打开，降级到直读 PostgreSQL。所有 self-healing 动作都记录 audit log。

## 项目深度

### 17. 这个项目最难的技术决策是什么？

选 LangGraph vs 手写 agent loop。最终选 LangGraph 因为它的声明式图定义让 agent 拓扑一目了然，checkpointing 开箱即用。但代价是调试困难 — 条件边的执行路径在复杂场景下难以追踪，需要依赖 LangSmith 的 tracing。如果重来一次，对于简单 agent（≤3 步）会手写，复杂 agent（5+ 步）用 LangGraph。

### 18. 如果数据量增长 10 倍，哪些地方会先出问题？

1) Milvus 单机 1M 向量 → 10M 需要分片（sharding），目前是单机部署；2) Neo4j 因果图节点从 10 万到 100 万，需要优化 Cypher 查询 + 增加索引；3) SSE 连接从 500 → 5,000，需要从单机推送改为 Redis PubSub + 多 Pod 广播。这三个已经在架构设计中预留了扩展点。

### 19. 你对 Human-in-the-loop 的理解是什么？什么时候需要，什么时候不需要？

需要人工介入的场景：1) AI 置信度 < 80%；2) 涉及安全/合规的决策（如建议停产）；3) 操作员覆盖了 AI 建议（记录原因用于模型改进）。不需要的场景：1) 高置信度（>95%）的常规分类；2) 审计日志生成（纯记录，不涉及决策）；3) 数据格式转换。核心原则：**AI 建议，人类决策，系统记录**。

### 20. 给你 3 个月时间重写这个项目，你会改什么？

1) 用 async LangGraph（目前是 sync，Celery worker 内部跑 sync graph）；2) 引入 feature flag 系统（目前是环境变量切换）；3) 添加 API versioning（目前是 v1 only）；4) 用 Pydantic v2 的 computed_field 重构部分 schema；5) 添加更完善的 integration test（目前偏重 unit test）。
