"""tests/unit/test_domain/test_value_objects.py"""
import pytest
from datetime import datetime, timedelta
from domain.quality.value_objects import DefectCode, BatchNumber, WorkOrderNumber, DateRange


class TestDefectCode:
    def test_valid_defect_code(self):
        dc = DefectCode(code="D-032")
        assert str(dc) == "D-032"

    def test_invalid_defect_code_format(self):
        with pytest.raises(ValueError):
            DefectCode(code="invalid")

    def test_defect_code_too_short(self):
        with pytest.raises(ValueError):
            DefectCode(code="D-0")


class TestBatchNumber:
    def test_valid_batch_number(self):
        bn = BatchNumber(value="LON-2024-BATCH-001")
        assert str(bn) == "LON-2024-BATCH-001"

    def test_batch_number_too_short(self):
        with pytest.raises(ValueError):
            BatchNumber(value="AB")


class TestDateRange:
    def test_contains(self):
        now = datetime.utcnow()
        dr = DateRange(start=now - timedelta(days=7), end=now + timedelta(days=7))
        assert dr.contains(now) is True

    def test_does_not_contain(self):
        now = datetime.utcnow()
        dr = DateRange(start=now + timedelta(days=1), end=now + timedelta(days=7))
        assert dr.contains(now) is False
