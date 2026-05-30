"""repositories/neo4j/graph_repository.py — Neo4j graph database access"""
from neo4j import AsyncGraphDatabase, AsyncDriver
from configs.settings import settings


class Neo4jGraphRepository:
    """Neo4j 图数据库基础仓储。

    封装 Neo4j 异步驱动的连接管理和查询执行，
    自动注入 factory_id 参数确保多租户数据隔离。

    Attributes:
        factory_id: 工厂标识（多租户隔离）。
    """

    def __init__(self, factory_id: str):
        """初始化 Neo4j 图数据库基础仓储。

        Args:
            factory_id: 工厂标识（多租户隔离）。
        """
        self.factory_id = factory_id
        self._driver: AsyncDriver | None = None

    def _get_driver(self) -> AsyncDriver:
        """获取或创建 Neo4j 异步驱动实例（懒加载）。

        Returns:
            AsyncDriver: Neo4j 异步驱动实例。
        """
        if self._driver is None:
            self._driver = AsyncGraphDatabase.driver(
                settings.infra.NEO4J_URL,
                auth=(settings.infra.NEO4J_USER, settings.infra.NEO4J_PASSWORD),
            )
        return self._driver

    async def close(self) -> None:
        """关闭 Neo4j 驱动连接，释放资源。"""
        if self._driver:
            await self._driver.close()
            self._driver = None

    async def run_query(self, cypher: str, params: dict | None = None) -> list[dict]:
        """执行 Cypher 查询并返回结果。

        自动向查询参数注入 factory_id 以确保租户隔离。

        Args:
            cypher: 参数化的 Cypher 查询语句。
            params: 查询参数字典。

        Returns:
            list[dict]: 查询结果列表，每条记录为一个字典。
        """
        params = params or {}
        params["factory_id"] = self.factory_id
        driver = self._get_driver()
        records, _, _ = await driver.execute_query(cypher, params)
        return [record.data() for record in records]

    async def ensure_node_has_factory(self, label: str, node_id: str) -> bool:
        """验证指定节点是否属于当前工厂。

        Args:
            label: 节点标签。
            node_id: 节点ID。

        Returns:
            bool: 节点存在且属于当前工厂时返回 True。
        """
        result = await self.run_query(
            f"MATCH (n:{label} {{id: $node_id}}) "
            "WHERE n.factory_id = $factory_id "
            "RETURN n.id AS id",
            {"node_id": node_id},
        )
        return len(result) > 0
