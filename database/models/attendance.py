"""SQLAlchemy model for attendance."""
from datetime import datetime, date
from sqlalchemy import Column, Integer, ForeignKey, Date, String, DateTime
from database.connection import Base


class Attendance(Base):
    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)
    politician_id = Column(Integer, ForeignKey("politicians.id"), nullable=False, index=True)
    session_id = Column(Integer, ForeignKey("sessions.id"), nullable=True, index=True)
    data = Column(Date, nullable=False, index=True)
    status = Column(String(64), nullable=False) # PRESENTE, AUSENTE, JUSTIFICADA
    created_at = Column(DateTime, default=datetime.utcnow)
