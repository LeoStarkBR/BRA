"""Pydantic schemas for politician (v2)."""
from typing import Optional
from pydantic import BaseModel
from datetime import date


class PoliticianRead(BaseModel):
    id: int
    nome: str
    partido: Optional[str]
    estado: Optional[str]
    ativo: bool
    patrimonio: Optional[float] = None
    foto_url: Optional[str] = None

    model_config = {"from_attributes": True}


class PoliticianList(BaseModel):
    items: list[PoliticianRead]
    total: int
    page: int
    size: int

    model_config = {"from_attributes": True}
