# Why This Is Not Overengineered

> **每个技术选择都必须有业务场景驱动。不要用"高级技术"作为理由。**

---

## 核心论点

这个项目用了 6 种技术（LangGraph、Neo4j、Milvus、Redis、SSE、3 种数据库），看起来多。但每个选择都由一个**具体的业务场景**驱动，不是"因为这个技术热门"。

---

## 1. LangGraph — 为什么不是简单的 if/else？

**业务场景：** 工厂质量缺陷分类有多个分支路径，且路径依赖 confidence score。

```
缺陷提交 → 数据验证 → AI 分类 → 置信度检查 →
  ├─ >90% 置信度 → 直接出结果
  ├─ 70-90% → RAG 补充上下文后重新分类
  └─ <70% → 升级到人工审核
```

**为什么不用 if/else：**
- 状态需要跨节点传递（classification result → RAG context → decision）
- 节点执行可能失败，需要恢复到上一个检查点
- 5 个 agent 之间的调用顺序根据输入动态变化
- 需要审计追踪（每个节点的输入/输出/决策）

**LangGraph 做了什么：** `StateGraph` + `conditional_edges` + `checkpointer` 恰好覆盖这三个需求。`StateGraph` 管理跨节点共享状态，`conditional_edges` 根据 confidence score 动态路由，`checkpointer` 提供免费的状态恢复和审计追踪。

**如果只有 1 个 agent + 1 种分类结果：** 一个 FastAPI endpoint 就够了，不需要 LangGraph。

---

## 2. Neo4j — 为什么不是 PostgreSQL 的 recursive CTE？

**业务场景：** 当一个 CNC 加工缺陷出现时，质量工程师需要追溯：
- 是哪台机器生产的？（Machine node）
- 这台机器最近维护过吗？（Maintenance node）
- 这一批次的材料来自哪个供应商？（Material node）
- 当时的环境温度/湿度有异常吗？（Environment node）
- 同一台机器的其他零件有类似缺陷吗？（cross-reference）

这是一条 4-6 跳的因果链遍历，涉及 5 种节点类型和 4 种关系类型。

**为什么不用 PostgreSQL recursive CTE：**
- Recursive CTE 在 4 跳以上性能退化到 8-12 秒（实测）
- 因果图 schema 会频繁变化（新缺陷类型 → 新因果关系 → 新关系类型）
- 图遍历是 index-free adjacency（O(1) per hop），SQL 是 index lookup（O(log n) per hop）

**Neo4j 做了什么：** 6-hop 遍历 = 420ms。关系类型过滤（`-[:CAUSED_BY|AFFECTS*1..6]->`）直接在存储层过滤，不需要 join。

**如果只有 2-3 跳的简单追溯：** PostgreSQL recursive CTE 就够了，不需要 Neo4j。

---

## 3. Milvus — 为什么不是 pgvector？

**业务场景：** 质量工程师输入一条缺陷描述："Surface roughness Ra 0.82 on aluminum housing"。系统需要从 1M+ 历史缺陷记录中找到最相似的 10 条。

**为什么不是 pgvector：**
- 1M+ 1536 维向量的 ANN 搜索，pgvector 的 IVF 索引 > 800ms
- Milvus 的 HNSW 索引 = 180ms
- 嵌入索引需要定期重建（新缺陷类型导致数据分布漂移），Milvus 的 `create_index()` + `build_index()` 比 pgvector 灵活
- 搜索负载（QPS）和 CRUD 负载隔离到不同数据库，避免互相影响

**如果只有 < 10 万条历史记录：** pgvector 完全够用，Milvus 是过度设计。

---

## 4. SSE — 为什么不是 WebSocket？

**业务场景：** 质量仪表盘需要实时展示最新缺陷检测结果。数据流是单向的：server → browser。没有需要从 browser → server 推送的实时数据（chat 输入走 HTTP POST）。

**为什么不是 WebSocket：**
- 单向数据流不需要双向协议
- SSE 通过标准 HTTP/2 代理，WebSocket 需要协议升级（Upgrade header）
- 浏览器 `EventSource` API 自带自动重连 + `Last-Event-ID` 断点续传
- SSE 不需要 sticky session（WebSocket 需要），负载均衡更简单

**如果有双向实时需求（如实时协作编辑）：** 应该用 WebSocket。

---

## 5. 7 维度评估框架 — 为什么不是只监控 accuracy？

**业务场景：** AI 系统在制造业的错误有不同的严重程度：
- 把"表面划痕"错分类为"裂纹" → 过杀（extra inspection cost，低风险）
- 把"裂纹"错分类为"表面划痕" → 漏检（defect reaches customer，高风险）
- 分类正确但置信度低 → 不确定（需要人工审核，成本可控）

**为什么不是只监控 accuracy：**
- Accuracy 75% 但所有漏检都是 critical defects → 不可接受
- Accuracy 95% 但 latency 5 秒 → 交互式 copilot 不可用
- Accuracy 95% 但 RAG context 不相关 → LLM 可能在幻觉
- Accuracy 95% 但审计追踪缺失 → 合规不通过

**7 维度做了什么：** 每个维度独立 gate，AND 逻辑（最弱维度 = 总分）。drift monitoring 在每个维度上独立追踪趋势。

**如果只有一个简单分类任务：** accuracy 就够了。

---

## 6. 三个数据库 — 为什么不是 PostgreSQL only？

**业务场景：** 三种不同性质的查询共享同一个数据模型会互相拖累。

| 查询类型 | 数据模型 | 数据库 | 替代方案 | 退化程度 |
|---------|---------|--------|---------|---------|
| "根据 ID 查 inspection record" | Relational | PostgreSQL | -- | 基准 |
| "从 defect 出发找 6-hop root cause" | Graph | Neo4j | PG recursive CTE | 20x 慢 |
| "语义搜索历史缺陷" | Vector | Milvus | pgvector | 5x 慢 |
| "最近 1 分钟内的请求计数" | KV | Redis | PG unlogged table | 正确性不同 |

**为什么不在 PostgreSQL 中做所有事：**
- 通用数据库在专用场景下性能退化 5-20 倍
- 不同查询模式共享同一个连接池 → 互相影响延迟
- Schema migration 影响所有 workload（graph schema 变化频繁但 relational schema 稳定）

**如果数据量 < 10 万条 + 查询模式简单：** PG-only 就够了。

---

## 总结

| 技术 | 触发条件（什么时候值得引入） | 不触发条件（什么时候是过度设计） |
|------|---------------------------|-------------------------------|
| LangGraph | 多 agent + 条件分支 + 状态跨节点共享 | 单 agent + 线性流程 |
| Neo4j | 4+ 跳关系遍历 + schema 频繁变化 | 2-3 跳简单 join |
| Milvus | 1M+ 向量 + < 200ms 延迟要求 | < 10 万条数据 |
| SSE | 单向实时推送 + 标准 HTTP 基础设施 | 双向实时通信 |
| 7-dim eval | 多维度质量要求 + 合规审计 | 简单分类任务 |
| 3 databases | 三种查询模式 + 各自 10x+ 性能差异 | 数据量小 + 查询简单 |

**面试核心叙事：** "每个技术引入都有量化的性能数据支撑。如果数据规模小 10 倍，我会去掉 Neo4j 和 Milvus，退回到 PG-only。这不是技术炫技 — 这是根据业务场景做的工程决策。"
