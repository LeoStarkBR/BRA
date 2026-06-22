"""Validators for Camara ETL payloads."""
from pydantic import BaseModel, Field
from typing import Optional


class DeputadoRaw(BaseModel):
    id: int
    nome: str
    nomeCivil: Optional[str] = None
    siglaPartido: Optional[str] = None
    siglaUf: Optional[str] = None


class DeputadoMapped(BaseModel):
    id: int
    nome: str
    nome_civil: Optional[str] = None
    partido: Optional[str] = None
    estado: Optional[str] = None

    model_config = {"extra": "ignore"}
