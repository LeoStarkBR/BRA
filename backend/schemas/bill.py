"""Pydantic schemas for Bill (v2)."""
from typing import Optional
from pydantic import BaseModel


class BillRead(BaseModel):
    id: int
    politician_id: int
    numero: Optional[str]
    ano: Optional[int]
    tipo: Optional[str]
    ementa: Optional[str]
    descricao: Optional[str]
    status: Optional[str]

    model_config = {"from_attributes": True}


class BillList(BaseModel):
    items: list[BillRead]
    total: int
    page: int
    size: int

    model_config = {"from_attributes": True}
