"""Pydantic schemas for compare endpoint."""
from typing import Optional
from pydantic import BaseModel


class CompareItem(BaseModel):
    politician_id: int
    nome: str
    partido: Optional[str]
    gastos: float
    presenca: int
    projetos: int
    votacoes: int
    patrimonio: float

    model_config = {"from_attributes": True}


class CompareResponse(BaseModel):
    items: list[CompareItem]

    model_config = {"from_attributes": True}
