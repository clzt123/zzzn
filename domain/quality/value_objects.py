"""domain/quality/value_objects.py — immutable domain value objects"""
from pydantic import BaseModel, Field
from datetime import datetime


class DefectCode(BaseModel):
    code: str = Field(..., pattern=r"^D-\d{3,5}$")

    def __str__(self) -> str:
        return self.code


class BatchNumber(BaseModel):
    value: str = Field(..., min_length=3, max_length=50)

    def __str__(self) -> str:
        return self.value


class WorkOrderNumber(BaseModel):
    value: str = Field(..., min_length=5, max_length=50)

    def __str__(self) -> str:
        return self.value


class DateRange(BaseModel):
    start: datetime
    end: datetime

    def contains(self, dt: datetime) -> bool:
        return self.start <= dt <= self.end
