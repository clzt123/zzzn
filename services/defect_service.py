"""services/defect_service.py"""
from services.base import BaseService
from common.exceptions import BusinessException


class DefectService(BaseService):
    async def get_defect_by_code(self, defect_code: str) -> dict | None:
        defect = await self.repos.defect.find_by_code(defect_code)
        if not defect:
            return None
        return self._to_dict(defect)

    async def get_top_defects(self, days: int = 7, limit: int = 10) -> list[dict]:
        return [
            {"defect_code": code, "count": cnt}
            for code, cnt in await self.repos.defect.top_by_count(days=days, limit=limit)
        ]

    async def get_recent_defects(self, days: int = 7, limit: int = 20) -> list[dict]:
        defects = await self.repos.defect.find_recent(days=days, limit=limit)
        return [self._to_dict(d) for d in defects]

    async def register_defect(self, data: dict) -> dict:
        from models.defect import Defect
        defect = Defect(
            defect_code=data["defect_code"],
            defect_type=data.get("defect_type", "other"),
            severity=data.get("severity", "minor"),
            station=data.get("station", ""),
            production_line=data.get("production_line", ""),
            material_batch=data.get("material_batch", ""),
            equipment_id=data.get("equipment_id", ""),
            symptom=data.get("symptom", ""),
            factory_id=self.factory_id,
        )
        await self.repos.defect.add(defect)
        return self._to_dict(defect)

    def _to_dict(self, defect) -> dict:
        return {
            "id": str(defect.id) if defect.id else None,
            "defect_code": defect.defect_code,
            "defect_type": defect.defect_type,
            "severity": defect.severity,
            "station": defect.station,
            "production_line": defect.production_line,
            "material_batch": defect.material_batch,
            "equipment_id": defect.equipment_id,
            "symptom": defect.symptom,
            "status": defect.status,
            "factory_id": defect.factory_id,
            "created_at": defect.created_at.isoformat() if defect.created_at else None,
        }
