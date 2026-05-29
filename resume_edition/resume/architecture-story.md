# Architecture Story — STAR Format

## Situation（背景）

某电子制造工厂的质检流程依赖人工目检 + 基础规则引擎，存在三个痛点：
1. **缺陷漏检率高** — 规则引擎只能覆盖已知缺陷类型（约 60%），新型缺陷完全依赖操作员经验
2. **根因分析慢** — 一个缺陷从发现到定位根因平均需要 4 小时，涉及跨部门手动追溯
3. **报告生成耗时** — 质量日报/周报需要人工从多个系统收集数据、整理格式，每次 2-3 小时

工厂已部署 MES 系统收集质量检测数据，但缺乏 AI 能力将这些数据转化为实时洞察。

## Task（任务）

设计并实现一个 **AI Copilot 平台**，核心要求：
- 实时分析 MES 检测数据，自动识别和分类缺陷
- 在 Neo4j 因果图谱中自动追溯根因（6-hop 以内）
- 生成结构化质量报告（可导出 JSON/Markdown/PDF）
- 预测未来 48 小时内的缺陷风险
- 所有 AI 决策可审计、可追溯
- 支持 Multi-tenant（多个工厂/产线隔离）

## Action（行动）

### Phase 1: 基础架构（2 周）
- 搭建 FastAPI + Celery 分层架构（API → Application Service → Domain Service → Repository）
- PostgreSQL schema 设计（质量记录、缺陷、审计日志）+ Alembic migration
- Pydantic v2 API schema + 输入验证

### Phase 2: AI 编排（3 周）
- 设计 5-agent LangGraph 工作流（Copilot / RCA / Report / Risk / Trace）
- Claude API 集成 + prompt 模板管理（YAML 版本控制）
- Milvus 向量库搭建 + 历史缺陷 embedding（text-embedding-3-large, 1536-dim）
- RAG pipeline: 检索相似缺陷 → 组装 context → LLM 推理

### Phase 3: 因果分析（2 周）
- Neo4j 因果图谱建模（Defect → Machine → Process → Material → RootCause）
- 参数化 Cypher 查询模板（防止注入）
- 6-hop 遍历性能优化（节点嵌入索引 + 查询缓存）

### Phase 4: 治理 + 评估（2 周）
- 7 维度质量评估框架（准确率/延迟/安全/相关性/一致性/完整性/治理）
- 每日漂移检测 + golden cases 基准对比
- Human-in-the-loop 审批工作流（低置信度 → 人工审核 → 反馈闭环）
- Constitutional AI 治理（Agent 边界执行 + 输出护栏）

### Phase 5: 前端 + 部署（2 周）
- Next.js 14 前端（实时 dashboard + SSE streaming + Chat UI）
- Docker Compose 本地开发环境
- K8s 部署配置 + ArgoCD GitOps
- Prometheus + Grafana 监控面板

## Result（成果）

- **准确率**: 缺陷分类 96.8%，RCA 根因定位 92.3%
- **效率提升**: 根因分析从 4 小时缩短到 2 分钟（120x）
- **报告自动化**: 质量报告从 2-3 小时人工 → 30 秒自动生成
- **系统性能**: API p95 延迟 89ms，500 并发 98.5% 通过率
- **工程质量**: 1,280 单元测试，1,417 总测试，7 维度质量门全部 PASS
- **可观测性**: 10+ Grafana 面板，全链路 OpenTelemetry tracing
