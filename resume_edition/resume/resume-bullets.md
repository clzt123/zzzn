# Resume Bullets (STAR Format)

---

## 1. AI 编排与多智能体协作 (Multi-Agent Orchestration)

- 设计并实现了基于 LangGraph 的多智能体协作系统（Supervisor + RCA/Risk/Report 3 个子 Agent），通过状态图编排替代线性 Chain，支持条件分支和并行工具调用；将单次根因分析耗时从人工平均 45 分钟压缩至 3 分钟，日处理能力从 20 次提升至 2000+ 次。

- 引入动态 Agent 路由机制，由 Supervisor Agent 根据用户意图和上下文自动分发任务至子 Agent，结合工具检索 (Tool Retrieval) 策略为每个子 Agent 动态挂载 15+ 领域工具（MES 查询、SPC 数据拉取、工艺文档检索等），工具调用准确率从初版 72% 提升至 94%。

- 设计实现人机协同断点机制 (Human-in-the-Loop)，在关键决策节点（如停产建议、批量召回判断）挂起 Agent 流程等待人工确认，将高风险误判率降低了 60%，同时保证了分析流程的完整可追溯性。

---

## 2. 企业级 AI 治理与质量保障 (AI Governance & Quality)

- 从零搭建 AI 治理基础设施，包括 Prompt 模板版本管理（基于 YAML 配置 + Git）、Guardrails 输入输出护栏（PII 脱敏、领域合规校验、幻觉检测）、以及自动化评测管线；将 AI 输出合规率从 83% 提升至 98%。

- 设计 LLM-as-Judge 自动评测体系，构建了覆盖 RCA 准确性、报告完整性、风险评估合理性 3 个维度的评分规则和 Golden Dataset（200+ 标注样本），实现每次模型或 Prompt 变更后的自动化回归评测，将 Prompt 迭代周期从 5 天缩短至 1 天。

---

## 3. 高性能流式 AI 服务 (High-Performance Streaming AI Service)

- 构建 SSE 流式 AI 服务层，基于 FastAPI + asyncio 实现异步非阻塞流式响应，后端通过 LangGraph 的 astream_events API 实时推送 Agent 思考步骤、工具调用和中间结果至前端，首字节时间 (TTFB) 控制在 800ms 以内，支持 500+ 并发连接。

- 优化 RAG 检索链路，引入查询重写 (Query Rewriting)、混合检索 (向量 + BM25) 和重排序 (Cross-encoder Reranker) 三阶段 Pipeline，将知识检索命中率 (Hit@5) 从 68% 提升至 91%，端到端问答延迟降低了 40%。
