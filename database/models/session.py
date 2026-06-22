"""SQLAlchemy model for sessions and attendance (sessões e presenças)."""
from datetime import datetime, date
from sqlalchemy import Column, Integer, ForeignKey, String, DateTime, Date, Boolean
from database.connection import Base

class Session(Base):
    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)
    data = Column(Date, nullable=False, index=True)
    tipo = Column(String(64), nullable=True)  # e.g., 'PLENARIO', 'COMISSAO'
    casa = Column(String(20), nullable=False, default="CAMARA")
    created_at = Column(DateTime, default=datetime.utcnow)


