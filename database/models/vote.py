"""SQLAlchemy model for vote."""
from datetime import datetime, date
from sqlalchemy import Column, Integer, ForeignKey, String, DateTime, Date
from database.connection import Base


class Vote(Base):
    __tablename__ = "votes"

    id = Column(Integer, primary_key=True, index=True)
    politician_id = Column(Integer, ForeignKey("politicians.id"), nullable=False, index=True)
    bill_id = Column(Integer, ForeignKey("bills.id"), nullable=True, index=True)
    projeto = Column(String(256), nullable=True)
    resultado = Column(String(128), nullable=True)
    voto = Column(String(64), nullable=True) # SIM, NAO, ABSTENCAO, AUSENTE
    origem = Column(String(20), nullable=False, default="CAMARA")
    data = Column(Date, nullable=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
