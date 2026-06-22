"""Input schemas for Attendance create/update."""
from typing import Optional
from datetime import date
from pydantic import BaseModel


class AttendanceCreate(BaseModel):
    politician_id: int
    data: date
    situacao: str


class AttendanceUpdate(BaseModel):
    data: Optional[date]
    situacao: Optional[str]
