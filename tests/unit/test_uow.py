"""tests/unit/test_uow.py"""
import pytest
from unittest.mock import AsyncMock, MagicMock
from common.uow.sqlalchemy_uow import SqlAlchemyUnitOfWork


class TestSqlAlchemyUnitOfWork:
    @pytest.fixture
    def session_factory(self):
        factory = MagicMock()
        factory.return_value = AsyncMock()
        return factory

    @pytest.fixture
    def uow(self, session_factory):
        return SqlAlchemyUnitOfWork(session_factory, factory_id="lonhua")

    @pytest.mark.asyncio
    async def test_uow_creates_session_on_enter(self, uow, session_factory):
        async with uow as ctx:
            assert ctx.session is not None
            session_factory.assert_called_once()

    @pytest.mark.asyncio
    async def test_uow_does_not_auto_commit_on_success_exit(self, uow):
        async with uow:
            pass
        uow.session.commit.assert_not_awaited()  # Commit must be explicit, not automatic

    @pytest.mark.asyncio
    async def test_uow_rolls_back_on_exception(self, uow):
        with pytest.raises(ValueError):
            async with uow:
                raise ValueError("test error")
        uow.session.rollback.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_uow_closes_session(self, uow):
        async with uow:
            pass
        uow.session.close.assert_awaited_once()

    @pytest.mark.asyncio
    async def test_uow_stores_factory_id(self, uow):
        assert uow.factory_id == "lonhua"
