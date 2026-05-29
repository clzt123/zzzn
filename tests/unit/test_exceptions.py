"""tests/unit/test_exceptions.py"""
import pytest
from common.exceptions.base import QualityPlatformException
from common.exceptions.business import BusinessException
from common.exceptions.agent import AgentException
from common.exceptions.graph import GraphQueryException
from common.exceptions.rag import RAGException
from common.exceptions.auth import PermissionException


class TestExceptions:
    def test_base_exception_has_code_message(self):
        exc = QualityPlatformException(code="TEST_ERR", message="test")
        assert exc.code == "TEST_ERR"
        assert exc.message == "test"
        assert exc.details == {}

    def test_base_exception_with_details(self):
        exc = QualityPlatformException(code="E001", message="msg", details={"key": "val"})
        assert exc.details == {"key": "val"}

    def test_business_exception_is_platform_exception(self):
        exc = BusinessException(code="BIZ_001", message="CAPA not found")
        assert isinstance(exc, QualityPlatformException)
        assert exc.code == "BIZ_001"

    def test_agent_exception_is_platform_exception(self):
        exc = AgentException(code="AGT_001", message="Max retry exceeded")
        assert isinstance(exc, QualityPlatformException)

    def test_graph_query_exception_is_platform_exception(self):
        exc = GraphQueryException(code="GPH_001", message="Cypher syntax error")
        assert isinstance(exc, QualityPlatformException)

    def test_rag_exception_is_platform_exception(self):
        exc = RAGException(code="RAG_001", message="Embedding failed")
        assert isinstance(exc, QualityPlatformException)

    def test_permission_exception_is_platform_exception(self):
        exc = PermissionException(code="AUTH_001", message="Access denied")
        assert isinstance(exc, QualityPlatformException)

    def test_exception_string_representation(self):
        exc = BusinessException(code="E001", message="test message")
        assert str(exc) == "[E001] test message"
