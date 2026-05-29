"""tests/unit/test_repositories/test_base_repository.py"""
import pytest
from unittest.mock import AsyncMock, MagicMock
from repositories.base import BaseRepository
from models.defect import Defect


class TestBaseRepository:
    @pytest.fixture
    def session(self):
        return AsyncMock()

    @pytest.fixture
    def repo(self, session):
        return BaseRepository[Defect](session, factory_id="lonhua", model=Defect)

    @pytest.mark.asyncio
    async def test_find_all_builds_factory_filtered_query(self, repo, session):
        mock_result = MagicMock()
        mock_result.scalars.return_value.all.return_value = []
        session.execute = AsyncMock(return_value=mock_result)

        await repo.find_all(limit=50)

        call_args = session.execute.call_args[0][0]
        sql_str = str(call_args.compile(compile_kwargs={"literal_binds": True}))
        assert "lonhua" in sql_str
        assert "defects" in sql_str

    @pytest.mark.asyncio
    async def test_add_calls_session_add(self, repo, session):
        defect = Defect(defect_code="D001", factory_id="lonhua")
        result = await repo.add(defect)
        session.add.assert_called_once_with(defect)
        assert result == defect

    @pytest.mark.asyncio
    async def test_delete_calls_session_delete(self, repo, session):
        defect = Defect(defect_code="D001", factory_id="lonhua")
        await repo.delete(defect)
        session.delete.assert_called_once_with(defect)
