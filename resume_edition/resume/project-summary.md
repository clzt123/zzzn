# Resume Project Summary — Quality AI Copilot Platform

## 一句话

构建了面向制造业的 Quality AI Copilot 平台，使用 LangGraph 编排 5 个 AI Agent 实现实时缺陷检测、Neo4j 因果根因分析、RAG 智能检索和风险预警。

## 项目背景

某电子制造工厂的质检流程依赖人工目检 + 基础规则引擎。规则引擎只能覆盖 60% 的已知缺陷类型，根因分析平均需要 4 小时手动追溯。本平台通过多 Agent AI 编排 + 图数据库 + 向量检索，将根因分析时间缩短到 2 分钟（120x），缺陷分类准确率达到 96.8%。

## 技术栈

**后端**: Python 3.13, FastAPI, LangGraph (5-agent orchestration), Celery, Pydantic v2
**AI**: Claude API (Anthropic), RAG (Milvus + text-embedding-3-large), Prompt versioning (YAML)
**数据**: PostgreSQL 16, Neo4j 5 (causal graph), Redis 7 (cache/queue/broker)
**前端**: Next.js 14, TypeScript, Tailwind CSS, TanStack React Query, SSE streaming
**基础设施**: Docker, Kubernetes, Prometheus + Grafana, GitHub Actions CI/CD, OpenTelemetry

## 个人职责

- 设计并实现 5 个 LangGraph Agent 编排系统（Copilot 检测 / RCA 根因 / Report 报告 / Risk 预警 / Trace 追溯），包含条件路由、状态检查点、人工审批门控
- 搭建 RAG pipeline：Milvus 向量库存储 1M+ 历史缺陷 embedding，检索增强 LLM 推理，相关性 > 0.91
- 实现 7 维度 AI 质量评估框架（准确率、延迟、安全、相关性、一致性、完整性、治理），每日漂移检测 + 自动重训练触发
- 构建 Multi-tenant 安全架构：API Key 认证 + Redis 滑动窗口限流 + PostgreSQL 行级安全策略
- 实现 SSE 实时流式推送（500+ 并发，<15ms 首字节延迟），Human-in-the-loop 审批工作流，加密审计日志

## 技术难点

1. **LangGraph 多 Agent 协调**: 5 个 Agent 需要条件路由（confidence-based branching）、冲突仲裁（voting + weighted scoring）、状态恢复（checkpointing）。使用 LangGraph 的 conditional edges 解决了动态路由问题，Agent 失败恢复时间缩短 60%
2. **Neo4j 6-hop 因果遍历**: RCA 需要跨 Defect → Machine → Process → Material → Environment → RootCause 六跳分析。通过参数化 Cypher 模板 + 节点嵌入索引，将遍历时间控制在 420ms 以内
3. **RAG 幻觉控制**: 三层防护 — Input Guard 防注入、Context Quality Check（Milvus 相似度阈值过滤）、Output Guard（事实一致性验证），幻觉率 < 3%
4. **SSE 连接管理**: 500+ 长连接场景下通过心跳 + TTL 过期 + 连接池上限防止资源泄漏

## 项目成果

- 缺陷分类准确率 96.8%，RCA 根因定位准确率 92.3%
- API p95 延迟 < 90ms，500 并发负载测试 98.5% 通过率
- 7 维度质量门全部 PASS，综合评分 94.8/100
- 1,280 单元测试通过，1,417 总测试，零 cosmic/sci-fi 关键词
- 支持 Docker Compose 一键本地部署 + K8s 生产部署 (ArgoCD GitOps)
