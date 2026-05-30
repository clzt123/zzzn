"""repositories/neo4j/defect_repository.py — defect graph relationship queries"""
from repositories.neo4j.graph_repository import Neo4jGraphRepository


class DefectGraphRepository:
    """缺陷图谱仓储，封装缺陷关联的FMEA和物料关系查询。

    基于 Neo4j 图数据库，提供缺陷与失效模式和物料的关联检索。

    Attributes:
        db: Neo4j 图数据库基础仓储实例。
    """

    def __init__(self, db: Neo4jGraphRepository):
        """初始化缺陷图谱仓储。

        Args:
            db: Neo4j 图数据库基础仓储实例。
        """
        self.db = db

    async def find_related_fmeas(self, defect_type: str, limit: int = 10) -> list[dict]:
        """查找与指定缺陷类型相关的FMEA记录。

        Args:
            defect_type: 缺陷类型。
            limit: 最多返回条数，默认10。

        Returns:
            list[dict]: 相关FMEA记录，包含编号、失效模式、RPN和控制方法。
        """
        query = """
        MATCH (f:FMEA)-[:PREVENTS]->(d:Defect {defect_type: $defect_type})
        WHERE f.factory_id = $factory_id AND d.factory_id = $factory_id
        RETURN f.fmea_number AS fmea_number, f.failure_mode AS failure_mode,
               f.rpn AS rpn, f.control_method AS control_method
        LIMIT $limit
        """
        return await self.db.run_query(query, {"defect_type": defect_type, "limit": limit})

    async def find_defect_material_link(self, defect_code: str) -> list[dict]:
        """查找缺陷关联的物料信息。

        Args:
            defect_code: 缺陷编码。

        Returns:
            list[dict]: 关联的物料编码、名称和供应商信息。
        """
        query = """
        MATCH (d:Defect {defect_code: $defect_code})-[:RELATED_TO]->(m:Material)
        WHERE d.factory_id = $factory_id AND m.factory_id = $factory_id
        RETURN m.material_code AS material_code, m.material_name AS material_name,
               m.supplier AS supplier
        """
        return await self.db.run_query(query, {"defect_code": defect_code})
