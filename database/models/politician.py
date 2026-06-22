"""SQLAlchemy model for politician."""
from datetime import date, datetime
from sqlalchemy import Column, Integer, String, Boolean, Date, DateTime, Numeric, JSON
from database.connection import Base


class Politician(Base):
    __tablename__ = "politicians"

    id = Column(Integer, primary_key=True, index=True)
    tipo_parlamentar = Column(String(50), nullable=False, default="DEPUTADO_FEDERAL", index=True)
    nome = Column(String(256), nullable=False)
    nome_civil = Column(String(256), nullable=True)
    cpf_hash = Column(String(64), nullable=True, index=True)
    partido = Column(String(50), nullable=True)
    estado = Column(String(2), nullable=True)
    sexo = Column(String(10), nullable=True)
    foto_url = Column(String(1024), nullable=True)
    data_nascimento = Column(Date, nullable=True)
    escolaridade = Column(String(128), nullable=True)
    profissao = Column(String(256), nullable=True)
    patrimonio = Column(Numeric(18, 2), nullable=True)
    url_oficial = Column(String(1024), nullable=True)
    redes_sociais = Column(JSON, nullable=True)
    legislaturas = Column(JSON, nullable=True)
    mandato_inicio = Column(Date, nullable=True)
    mandato_fim = Column(Date, nullable=True)
    ativo = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
