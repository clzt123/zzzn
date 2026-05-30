"""repositories/neo4j/risk_repository.py — risk propagation graph queries"""
from repositories.neo4j.graph_repository import Neo4jGraphRepository


class RiskGraphRepository:
    """风险图谱仓储，封装设备缺陷历史和工位缺陷链查询。

    基于 Neo4j 图数据库，提供风险传播分析功能。

    Attributes:
        db: Neo4j 图数据库基础仓储实例。
    """

    def __init__(self, db: Neo4jGraphRepository):
        """初始化风险图谱仓储。

        Args:
            db: Neo4j 图数据库基础仓储实例。
        """
        self.db = db

    async def find_equipment_defect_history(self, equipment_code: str, limit: int = 20) -> list[dict]:
        """查询指定设备的缺陷历史。

        匹配由该设备造成的所有缺陷记录。

        Args:
            equipment_code: 设备编码。
            limit: 最多返回条数，默认20。

        Returns:
            list[dict]: 设备缺陷历史记录，包含编码、类型、严重程度和状态。
        """
        query = """
        MATCH (d:Defect)-[:CAUSED_BY]->(e:Equipment {equipment_code: $equipment_code})
        WHERE d.factory_id = $factory_id AND e.factory_id = $factory_id
        RETURN d.defect_code AS code, d.defect_type AS type, d.severity AS severity, d.status AS status
        ORDER BY d.created_at DESC
        LIMIT $limit
        """
        return await self.db.run_query(query, {"equipment_code": equipment_code, "limit": limit})

    async def find_station_defect_chain(self, station_code: str, limit: int = 30) -> list[dict]:
        """查询特定工位的缺陷链及其CAPA解决状态。

        从工位出发，沿生产路径匹配缺陷和关联的CAPA处理方案。

        Args:
            station_code: 工位编码。
            limit: 最多返回条数，默认30。

        Returns:
            list[dict]: 包含缺陷编码、严重程度和CAPA状态的记录列表。
        """
        query = """
        MATCH (d:Defect)-[:FOUND_IN]->(wo:WorkOrder)-[:PRODUCED_AT]->(s:Station {station_code: $station_code})
        WHERE d.factory_id = $factory_id AND s.factory_id = $factory_id
        OPTIONAL MATCH (d)-[:RESOLVED_BY]->(c:CAPA)
        WHERE c.factory_id = $factory_id
        RETURN d.defect_code AS code, d.severity AS severity, c.status AS capa_status
        LIMIT $limit
        """
        return await self.db.run_query(query, {"station_code": station_code, "limit": limit})
