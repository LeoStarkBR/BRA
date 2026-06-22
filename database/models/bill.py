"""SQLAlchemy model for bill (proposição)."""
from datetime import datetime, date
from sqlalchemy import Column, Integer, ForeignKey, String, DateTime, Text, JSON
from database.connection import Base

class Bill(Base):
    __tablename__ = "bills"

    id = Column(Integer, primary_key=True, index=True)
    politician_id = Column(Integer, ForeignKey("politicians.id"), nullable=False, index=True)
    numero = Column(String(64), nullable=True, index=True)
    ano = Column(Integer, nullable=True, index=True)
    tipo = Column(String(64), nullable=True)
    casa_origem = Column(String(20), nullable=True, default="CAMARA")
    ementa = Column(String(1024), nullable=True)
    descricao = Column(Text, nullable=True)
    status = Column(String(64), nullable=True)
    autores = Column(JSON, nullable=True)
    coautores = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
