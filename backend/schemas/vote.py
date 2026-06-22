"""Pydantic schemas for Vote (v2)."""
from datetime import date
from typing import Optional
from pydantic import BaseModel


class VoteRead(BaseModel):
    id: int
    politician_id: int
    projeto: Optional[str]
    voto: Optional[str]
    data: Optional[date]

    model_config = {"from_attributes": True}


class VoteList(BaseModel):
    items: list[VoteRead]
    total: int
    page: int
    size: int

    model_config = {"from_attributes": True}
