"""tests/unit/test_services/test_defect_service.py"""
import pytest
from unittest.mock import AsyncMock, MagicMock
from services.defect_service import DefectService
from services.base import ServiceContext


class TestDefectService:
    @pytest.fixture
    def mock_uow(self):
        uow = MagicMock()
        uow.repositories.defect = AsyncMock()
        return uow

    @pytest.fixture
    def context(self):
        return ServiceContext(factory_id="lonhua", user_id="u1", user_role="PQE")

    @pytest.fixture
    def service(self, mock_uow, context):
        return DefectService(mock_uow, context)

    @pytest.mark.asyncio
    async def test_get_top_defects(self, service, mock_uow):
        mock_uow.repositories.defect.top_by_count.return_value = [("D001", 5), ("D002", 3)]
        result = await service.get_top_defects(days=7, limit=10)
        assert len(result) == 2
        assert result[0] == {"defect_code": "D001", "count": 5}
        mock_uow.repositories.defect.top_by_count.assert_awaited_once_with(days=7, limit=10)

    @pytest.mark.asyncio
    async def test_get_defect_by_code_not_found(self, service, mock_uow):
        mock_uow.repositories.defect.find_by_code.return_value = None
        result = await service.get_defect_by_code("D-999")
        assert result is None

    @pytest.mark.asyncio
    async def test_register_defect(self, service, mock_uow):
        mock_uow.repositories.defect.add = AsyncMock(return_value=None)
        result = await service.register_defect({
            "defect_code": "D-001",
            "defect_type": "bridging",
            "symptom": "test symptom",
        })
        assert result["defect_code"] == "D-001"
        assert result["factory_id"] == "lonhua"
        mock_uow.repositories.defect.add.assert_called_once()
