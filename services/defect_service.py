"""services/defect_service.py"""
from services.base import BaseService
from common.exceptions import BusinessException


class DefectService(BaseService):
    """缺陷服务，提供缺陷记录的查询、统计和注册功能。

    继承自 BaseService，通过 self.repos.defect 访问缺陷仓库。

    Attributes:
        uow: 工作单元实例（继承自 BaseService）。
        context: 服务上下文（继承自 BaseService）。
        factory_id: 当前工厂标识符（继承自 BaseService）。
    """

    async def get_defect_by_code(self, defect_code: str) -> dict | None:
        """根据缺陷代码查询单个缺陷记录。

        Args:
            defect_code: 缺陷代码。

        Returns:
            dict | None: 缺陷记录字典，如果未找到则返回 None。
        """
        defect = await self.repos.defect.find_by_code(defect_code)
        if not defect:
            return None
        return self._to_dict(defect)

    async def get_top_defects(self, days: int = 7, limit: int = 10) -> list[dict]:
        """获取指定时间范围内出现次数最多的缺陷排行。

        Args:
            days: 统计天数范围，默认 7 天。
            limit: 返回的最大排名条数，默认 10。

        Returns:
            list[dict]: 缺陷排行列表，每个元素包含 defect_code 和 count。
        """
        return [
            {"defect_code": code, "count": cnt}
            for code, cnt in await self.repos.defect.top_by_count(days=days, limit=limit)
        ]

    async def get_recent_defects(self, days: int = 7, limit: int = 20) -> list[dict]:
        """获取最近指定天数内的缺陷记录。

        Args:
            days: 查询天数范围，默认 7 天。
            limit: 返回的最大记录数，默认 20。

        Returns:
            list[dict]: 缺陷记录列表。
        """
        defects = await self.repos.defect.find_recent(days=days, limit=limit)
        return [self._to_dict(d) for d in defects]

    async def register_defect(self, data: dict) -> dict:
        """注册一条新的缺陷记录。

        Args:
            data: 缺陷数据字典，必须包含 defect_code，可选包含 defect_type、
                severity、station、production_line 等字段。

        Returns:
            dict: 创建后的缺陷记录字典（含生成的 ID 和时间戳）。
        """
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
        """将缺陷实体对象转换为字典。

        Args:
            defect: 缺陷 ORM 实体对象。

        Returns:
            dict: 缺陷记录字典。
        """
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
