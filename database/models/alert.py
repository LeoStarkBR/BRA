"""SQLAlchemy model for alert."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from database.connection import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    politician_id = Column(Integer, ForeignKey("politicians.id", ondelete="CASCADE"), nullable=True, index=True)
    tipo = Column(String(64), nullable=False)  # e.g., "gasto_anormal", "ausencia_recorrente", "mudanca_partido", "novo_projeto"
    mensagem = Column(String(512), nullable=False)
    data = Column(DateTime, default=datetime.utcnow)
    created_at = Column(DateTime, default=datetime.utcnow)
