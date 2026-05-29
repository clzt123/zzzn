"""services/capa_service.py"""
from services.base import BaseService
from common.exceptions import BusinessException
from domain.quality.enums import CAPAStatus


class CAPAService(BaseService):
    async def get_overdue_capas(self) -> list[dict]:
        capas = await self.repos.capa.find_overdue()
        return [self._to_dict(c) for c in capas]

    async def find_by_status(self, status: str, limit: int = 50) -> list[dict]:
        capas = await self.repos.capa.find_by_status(status, limit=limit)
        return [self._to_dict(c) for c in capas]

    async def close_capa(self, capa_id: str, comment: str, event_bus=None) -> dict:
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
        return {
            "id": str(capa.id) if capa.id else None,
            "capa_number": capa.capa_number,
            "action_plan": capa.action_plan,
            "status": capa.status,
            "assigned_to": capa.assigned_to,
            "due_date": capa.due_date.isoformat() if capa.due_date else None,
            "factory_id": capa.factory_id,
        }
