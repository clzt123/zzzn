"""tests/unit/test_services/test_base_service.py"""
import pytest
from unittest.mock import MagicMock
from services.base import BaseService, ServiceContext


class TestServiceContext:
    def test_service_context_creation(self):
        ctx = ServiceContext(factory_id="lonhua", user_id="u1", user_role="PQE")
        assert ctx.factory_id == "lonhua"
        assert ctx.user_id == "u1"
        assert ctx.user_role == "PQE"


class TestBaseService:
    @pytest.fixture
    def mock_uow(self):
        uow = MagicMock()
        uow.repositories = MagicMock()
        return uow

    @pytest.fixture
    def context(self):
        return ServiceContext(factory_id="lonhua", user_id="u1", user_role="PQE")

    @pytest.fixture
    def service(self, mock_uow, context):
        return BaseService(mock_uow, context)

    def test_service_has_factory_id(self, service):
        assert service.factory_id == "lonhua"

    def test_service_exposes_repos_from_uow(self, service, mock_uow):
        assert service.repos == mock_uow.repositories

    def test_service_context_accessible(self, service, context):
        assert service.context == context
        assert service.context.user_role == "PQE"
