"""SQLAlchemy model for company."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime
from database.connection import Base


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(512), nullable=False)
    cnpj = Column(String(20), nullable=True, index=True)
    cidade = Column(String(128), nullable=True)
    estado = Column(String(2), nullable=True)
    atividade_principal = Column(String(256), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
