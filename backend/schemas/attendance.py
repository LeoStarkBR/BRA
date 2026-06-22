"""Pydantic schemas for Attendance (v2)."""
from datetime import date
from typing import Optional
from pydantic import BaseModel


class AttendanceRead(BaseModel):
    id: int
    politician_id: int
    data: date
    status: str

    model_config = {"from_attributes": True}


class AttendanceList(BaseModel):
    items: list[AttendanceRead]
    total: int
    page: int
    size: int

    model_config = {"from_attributes": True}
