"""Input schemas for Expense create/update."""
from typing import Optional
from datetime import date
from pydantic import BaseModel


class ExpenseCreate(BaseModel):
    politician_id: int
    data_documento: Optional[date]
    ano: Optional[int]
    mes: Optional[int]
    categoria: Optional[str]
    fornecedor: Optional[str]
    cnpj: Optional[str]
    valor: float
    documento_url: Optional[str]


class ExpenseUpdate(BaseModel):
    data_documento: Optional[date]
    ano: Optional[int]
    mes: Optional[int]
    categoria: Optional[str]
    fornecedor: Optional[str]
    cnpj: Optional[str]
    valor: Optional[float]
    documento_url: Optional[str]
