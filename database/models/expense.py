"""SQLAlchemy model for expense."""
from datetime import datetime, date
from sqlalchemy import Column, Integer, ForeignKey, Date, String, Numeric, DateTime
from database.connection import Base


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)
    origem = Column(String(20), nullable=False, default="CAMARA", index=True)
    politician_id = Column(Integer, ForeignKey("politicians.id"), nullable=False, index=True)
    data_documento = Column(Date, nullable=True)
    ano = Column(Integer, nullable=True, index=True)
    mes = Column(Integer, nullable=True, index=True)
    categoria = Column(String(128), nullable=True)
    subcategoria = Column(String(256), nullable=True)
    fornecedor = Column(String(256), nullable=True)
    cnpj = Column(String(20), nullable=True, index=True)
    valor = Column(Numeric(18, 2), nullable=False)
    cidade = Column(String(128), nullable=True)
    estado = Column(String(2), nullable=True)
    documento_url = Column(String(1024), nullable=True)
    fonte = Column(String(256), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
