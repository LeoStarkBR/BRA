"""SQLAlchemy model for speeches (discursos)."""
from datetime import datetime, date
from sqlalchemy import Column, Integer, ForeignKey, String, DateTime, Text, Date
from database.connection import Base

class Speech(Base):
    __tablename__ = "speeches"

    id = Column(Integer, primary_key=True, index=True)
    politician_id = Column(Integer, ForeignKey("politicians.id"), nullable=False, index=True)
    data = Column(Date, nullable=False, index=True)
    tema = Column(String(256), nullable=True)
    texto = Column(Text, nullable=False)
    sessao = Column(String(128), nullable=True)
    casa = Column(String(20), nullable=False, default="CAMARA")
    created_at = Column(DateTime, default=datetime.utcnow)
