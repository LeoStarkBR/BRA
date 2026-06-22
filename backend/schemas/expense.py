"""Pydantic schemas for Expense (v2)."""
from datetime import date
from typing import Optional
from pydantic import BaseModel


class ExpenseRead(BaseModel):
    id: int
    politician_id: int
    data_documento: Optional[date]
    ano: Optional[int]
    mes: Optional[int]
    categoria: Optional[str]
    fornecedor: Optional[str]
    cnpj: Optional[str]
    valor: float
    documento_url: Optional[str]

    model_config = {"from_attributes": True}


class ExpenseList(BaseModel):
    items: list[ExpenseRead]
    total: int
    page: int
    size: int

    model_config = {"from_attributes": True}
