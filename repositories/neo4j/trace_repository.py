"""repositories/neo4j/trace_repository.py — BOM trace and defect similarity graph queries"""
from repositories.neo4j.graph_repository import Neo4jGraphRepository


class TraceGraphRepository:
    def __init__(self, db: Neo4jGraphRepository):
        self.db = db

    async def trace_batch_impact(self, batch_number: str) -> list[dict]:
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
