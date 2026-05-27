"""repositories/neo4j/defect_repository.py — defect graph relationship queries"""
from repositories.neo4j.graph_repository import Neo4jGraphRepository


class DefectGraphRepository:
    def __init__(self, db: Neo4jGraphRepository):
        self.db = db

    async def find_related_fmeas(self, defect_type: str, limit: int = 10) -> list[dict]:
        query = """
        MATCH (f:FMEA)-[:PREVENTS]->(d:Defect {defect_type: $defect_type})
        WHERE f.factory_id = $factory_id AND d.factory_id = $factory_id
        RETURN f.fmea_number AS fmea_number, f.failure_mode AS failure_mode,
               f.rpn AS rpn, f.control_method AS control_method
        LIMIT $limit
        """
        return await self.db.run_query(query, {"defect_type": defect_type, "limit": limit})

    async def find_defect_material_link(self, defect_code: str) -> list[dict]:
        query = """
        MATCH (d:Defect {defect_code: $defect_code})-[:RELATED_TO]->(m:Material)
        WHERE d.factory_id = $factory_id AND m.factory_id = $factory_id
        RETURN m.material_code AS material_code, m.material_name AS material_name,
               m.supplier AS supplier
        """
        return await self.db.run_query(query, {"defect_code": defect_code})
