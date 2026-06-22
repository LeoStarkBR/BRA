"""Pydantic schemas for Company (v2)."""
from typing import Optional
from pydantic import BaseModel


class CompanyRead(BaseModel):
    id: int
    nome: str
    cnpj: Optional[str]
    cidade: Optional[str]
    estado: Optional[str]
    atividade_principal: Optional[str]
    total_recebido: Optional[float] = None

    model_config = {"from_attributes": True}


class CompanyCreate(BaseModel):
    nome: str
    cnpj: Optional[str]
    cidade: Optional[str]
    estado: Optional[str]
    atividade_principal: Optional[str]


class CompanyUpdate(BaseModel):
    nome: Optional[str]
    cnpj: Optional[str]
    cidade: Optional[str]
    estado: Optional[str]
    atividade_principal: Optional[str]


class CompanyList(BaseModel):
    items: list[CompanyRead]
    total: int
    page: int
    size: int

    model_config = {"from_attributes": True}
