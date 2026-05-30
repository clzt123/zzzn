"""repositories 包 -- 数据访问层根模块。

本包提供统一的数据访问接口，按存储后端组织：
- postgres: 关系型数据库仓储（SQLAlchemy 异步）
- neo4j: 图数据库仓储
- milvus: 向量数据库仓储
- query_dsl: 查询DSL（SQL/Cypher模板）
"""
