"""services/capa_service.py"""
from services.base import BaseService
from common.exceptions import BusinessException
from domain.quality.enums import CAPAStatus


class CAPAService(BaseService):
    """CAPA（纠正与预防措施）服务，管理质量改进流程。

    继承自 BaseService，提供 CAPA 状态查询、逾期检测和关闭操作。
    """

    async def get_overdue_capas(self) -> list[dict]:
        """获取所有逾期的 CAPA 记录。

        Returns:
            list[dict]: 逾期 CAPA 记录列表。
        """
        capas = await self.repos.capa.find_overdue()
        return [self._to_dict(c) for c in capas]

    async def find_by_status(self, status: str, limit: int = 50) -> list[dict]:
        """按状态查询 CAPA 记录。

        Args:
            status: CAPA 状态（如 open、in_progress、closed）。
            limit: 返回的最大记录数，默认 50。

        Returns:
            list[dict]: 匹配状态的 CAPA 记录列表。
        """
        capas = await self.repos.capa.find_by_status(status, limit=limit)
        return [self._to_dict(c) for c in capas]

    async def close_capa(self, capa_id: str, comment: str, event_bus=None) -> dict:
        """关闭指定的 CAPA 记录并发布领域事件。

        Args:
            capa_id: CAPA 记录 ID。
            comment: 关闭备注。
            event_bus: 可选的事件总线，用于发布 CAPAClosedEvent 领域事件。

        Returns:
            dict: 更新后的 CAPA 记录字典。

        Raises:
            BusinessException: 如果 CAPA 记录不存在。
        """
        capa = await self.repos.capa.find_by_id(capa_id)
        if not capa:
            raise BusinessException(code="NOT_FOUND", message=f"CAPA {capa_id} not found")
        capa.status = CAPAStatus.CLOSED
        await self.repos.capa.update(capa)
        if event_bus:
            from common.events.domain_events import CAPAClosedEvent
            await event_bus.publish(CAPAClosedEvent(
                factory_id=self.factory_id,
                payload={"capa_id": str(capa.id), "capa_number": capa.capa_number},
            ))
        return self._to_dict(capa)

    def _to_dict(self, capa) -> dict:
        """将 CAPA 实体对象转换为字典。

        Args:
            capa: CAPA ORM 实体对象。

        Returns:
            dict: CAPA 记录字典。
        """
        return {
            "id": str(capa.id) if capa.id else None,
            "capa_number": capa.capa_number,
            "action_plan": capa.action_plan,
            "status": capa.status,
            "assigned_to": capa.assigned_to,
            "due_date": capa.due_date.isoformat() if capa.due_date else None,
            "factory_id": capa.factory_id,
        }
