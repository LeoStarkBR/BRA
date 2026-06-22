"""SQLAlchemy model for amendments (emendas parlamentares)."""
from datetime import datetime
from sqlalchemy import Column, Integer, ForeignKey, String, DateTime, Numeric
from database.connection import Base

class Amendment(Base):
    __tablename__ = "amendments"

    id = Column(Integer, primary_key=True, index=True)
    politician_id = Column(Integer, ForeignKey("politicians.id"), nullable=False, index=True)
    ano = Column(Integer, nullable=False, index=True)
    tipo = Column(String(64), nullable=True)
    valor = Column(Numeric(18, 2), nullable=False)
    beneficiario = Column(String(256), nullable=True)
    estado = Column(String(2), nullable=True)
    municipio = Column(String(128), nullable=True)
    execucao = Column(Numeric(18, 2), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
