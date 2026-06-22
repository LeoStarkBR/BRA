"""Pydantic schemas for rankings responses."""
from typing import Optional
from pydantic import BaseModel


class RankingItem(BaseModel):
    politician_id: int
    nome: str
    partido: Optional[str]
    value: float

    model_config = {"from_attributes": True}


class RankingsResponse(BaseModel):
    maiores_gastos: list[RankingItem]
    mais_presentes: list[RankingItem]
    mais_projetos: list[RankingItem]
    maior_patrimonio: list[RankingItem]

    model_config = {"from_attributes": True}
