"""tests/unit/test_responses.py"""
import pytest
from pydantic import BaseModel
from common.responses.base import APIResponse, ErrorDetail


class TestAPIResponse:
    def test_success_response(self):
        resp = APIResponse.ok(data={"key": "value"})
        assert resp.success is True
        assert resp.code == "OK"
        assert resp.data == {"key": "value"}
        assert resp.error is None
        assert resp.trace_id is not None
        assert resp.timestamp is not None

    def test_error_response(self):
        detail = ErrorDetail(code="E001", message="Not found", details={"id": "123"})
        resp = APIResponse.fail(error=detail)
        assert resp.success is False
        assert resp.code == "ERROR"
        assert resp.error == detail
        assert resp.data is None

    def test_generic_success_with_typed_data(self):
        class TestData(BaseModel):
            name: str
            value: int

        resp = APIResponse[TestData].ok(data=TestData(name="test", value=42))
        assert resp.data.name == "test"
        assert resp.data.value == 42

    def test_success_has_trace_id(self):
        resp = APIResponse.ok(data=None)
        assert len(resp.trace_id) > 0
        assert isinstance(resp.trace_id, str)
