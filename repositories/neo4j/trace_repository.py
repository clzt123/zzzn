"""repositories/neo4j/trace_repository.py — BOM trace and defect similarity graph queries"""
from repositories.neo4j.graph_repository import Neo4jGraphRepository


class TraceGraphRepository:
    """追溯图谱仓储，封装批次追溯和缺陷相似度查询。

    基于 Neo4j 图数据库，提供 BOM 追溯、正向追溯和相似缺陷检索功能。

    Attributes:
        db: Neo4j 图数据库基础仓储实例。
    """

    def __init__(self, db: Neo4jGraphRepository):
        """初始化追溯图谱仓储。

        Args:
            db: Neo4j 图数据库基础仓储实例。
        """
        self.db = db

    async def trace_batch_impact(self, batch_number: str) -> list[dict]:
        """追溯批次的物料影响范围。

        从批次出发，沿物料->工单->缺陷路径追溯受影响的所有工单和缺陷。

        Args:
            batch_number: 批次编号。

        Returns:
            list[dict]: 包含受影响的工单编号和缺陷编码的字典列表。
        """
        query = """
        MATCH (b:Batch {batch_number: $batch_number})
        WHERE b.factory_id = $factory_id
        MATCH (b)-[:BELONGS_TO]->(m:Material)
        MATCH (m)-[:USED_IN]->(wo:WorkOrder)
        WHERE wo.factory_id = $factory_id
        MATCH (d:Defect)-[:FOUND_IN]->(wo)
        WHERE d.factory_id = $factory_id
        RETURN wo.wo_number AS work_order, d.defect_code AS defect
        LIMIT 100
        """
        return await self.db.run_query(query, {"batch_number": batch_number})

    async def trace_forward_bom(self, material_code: str) -> list[dict]:
        """从物料正向追溯BOM结构。

        查找物料被哪些工单使用，以及关联的批次和客户投诉。

        Args:
            material_code: 物料编码。

        Returns:
            list[dict]: 包含工单、批次和客户投诉的图遍历结果。
        """
        query = """
        MATCH (m:Material {material_code: $material_code})
        WHERE m.factory_id = $factory_id
        MATCH (m)-[:USED_IN]->(wo:WorkOrder)
        WHERE wo.factory_id = $factory_id
        OPTIONAL MATCH (wo)-[:USES]->(b:Batch)
        WHERE b.factory_id = $factory_id
        OPTIONAL MATCH (cc:CustomerComplaint)-[:RELATED_TO]->(d:Defect)-[:FOUND_IN]->(wo)
        WHERE cc.factory_id = $factory_id AND d.factory_id = $factory_id
        RETURN wo, b, cc
        LIMIT 50
        """
        return await self.db.run_query(query, {"material_code": material_code})

    async def find_similar_defects(self, defect_type: str, station: str, limit: int = 10) -> list[dict]:
        """查找相同类型和工位的历史相似缺陷。

        Args:
            defect_type: 缺陷类型。
            station: 工位标识。
            limit: 最多返回条数，默认10。

        Returns:
            list[dict]: 相似缺陷的编码、症状和状态列表。
        """
        query = """
        MATCH (d1:Defect {defect_type: $defect_type})
        WHERE d1.factory_id = $factory_id
        MATCH (d1)-[:FOUND_IN]->(wo1:WorkOrder)-[:PRODUCED_AT]->(s:Station {station_code: $station})
        WHERE s.factory_id = $factory_id
        MATCH (d2:Defect)-[:FOUND_IN]->(wo2:WorkOrder)-[:PRODUCED_AT]->(s)
        WHERE d2.factory_id = $factory_id AND d2.id <> d1.id
        RETURN d2.defect_code AS code, d2.symptom AS symptom, d2.status AS status
        LIMIT $limit
        """
        return await self.db.run_query(query, {
            "defect_type": defect_type,
            "station": station,
            "limit": limit,
        })
