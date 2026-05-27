"""repositories/neo4j/graph_repository.py — Neo4j graph database access"""
from neo4j import AsyncGraphDatabase, AsyncDriver
from configs.settings import settings


class Neo4jGraphRepository:
    def __init__(self, factory_id: str):
        self.factory_id = factory_id
        self._driver: AsyncDriver | None = None

    def _get_driver(self) -> AsyncDriver:
        if self._driver is None:
            self._driver = AsyncGraphDatabase.driver(
                settings.infra.NEO4J_URL,
                auth=(settings.infra.NEO4J_USER, settings.infra.NEO4J_PASSWORD),
            )
        return self._driver

    async def close(self) -> None:
        if self._driver:
            await self._driver.close()
            self._driver = None

    async def run_query(self, cypher: str, params: dict | None = None) -> list[dict]:
        params = params or {}
        params["factory_id"] = self.factory_id
        driver = self._get_driver()
        records, _, _ = await driver.execute_query(cypher, params)
        return [record.data() for record in records]

    async def ensure_node_has_factory(self, label: str, node_id: str) -> bool:
        result = await self.run_query(
            f"MATCH (n:{label} {{id: $node_id}}) "
            "WHERE n.factory_id = $factory_id "
            "RETURN n.id AS id",
            {"node_id": node_id},
        )
        return len(result) > 0
