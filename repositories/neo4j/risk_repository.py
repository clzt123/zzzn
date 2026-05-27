"""repositories/neo4j/risk_repository.py — risk propagation graph queries"""
from repositories.neo4j.graph_repository import Neo4jGraphRepository


class RiskGraphRepository:
    def __init__(self, db: Neo4jGraphRepository):
        self.db = db

    async def find_equipment_defect_history(self, equipment_code: str, limit: int = 20) -> list[dict]:
        query = """
        MATCH (d:Defect)-[:CAUSED_BY]->(e:Equipment {equipment_code: $equipment_code})
        WHERE d.factory_id = $factory_id AND e.factory_id = $factory_id
        RETURN d.defect_code AS code, d.defect_type AS type, d.severity AS severity, d.status AS status
        ORDER BY d.created_at DESC
        LIMIT $limit
        """
        return await self.db.run_query(query, {"equipment_code": equipment_code, "limit": limit})

    async def find_station_defect_chain(self, station_code: str, limit: int = 30) -> list[dict]:
        query = """
        MATCH (d:Defect)-[:FOUND_IN]->(wo:WorkOrder)-[:PRODUCED_AT]->(s:Station {station_code: $station_code})
        WHERE d.factory_id = $factory_id AND s.factory_id = $factory_id
        OPTIONAL MATCH (d)-[:RESOLVED_BY]->(c:CAPA)
        WHERE c.factory_id = $factory_id
        RETURN d.defect_code AS code, d.severity AS severity, c.status AS capa_status
        LIMIT $limit
        """
        return await self.db.run_query(query, {"station_code": station_code, "limit": limit})
