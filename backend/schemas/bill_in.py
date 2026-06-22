"""Input schemas for Bill create/update."""
from typing import Optional
from pydantic import BaseModel


class BillCreate(BaseModel):
    politician_id: int
    numero: Optional[str]
    ano: Optional[int]
    tipo: Optional[str]
    ementa: Optional[str]
    descricao: Optional[str]
    status: Optional[str]


class BillUpdate(BaseModel):
    numero: Optional[str]
    ano: Optional[int]
    tipo: Optional[str]
    ementa: Optional[str]
    descricao: Optional[str]
    status: Optional[str]
