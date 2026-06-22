"""SQLAlchemy model for company."""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Float, JSON
from database.connection import Base


class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    nome = Column(String(512), nullable=False)
    cnpj = Column(String(20), nullable=True, index=True)
    cidade = Column(String(128), nullable=True)
    estado = Column(String(2), nullable=True)
    atividade_principal = Column(String(256), nullable=True)
    nome_fantasia = Column(String(512), nullable=True)
    cnae = Column(String(64), nullable=True)
    data_abertura = Column(String(32), nullable=True)
    capital_social = Column(Float, default=0.0)
    qsa = Column(JSON, nullable=True)
    
    valor_total_recebido = Column(Float, default=0.0)
    quantidade_transacoes = Column(Integer, default=0)
    quantidade_parlamentares = Column(Integer, default=0)
    qtd_deputados = Column(Integer, default=0)
    qtd_senadores = Column(Integer, default=0)
    anos_ativos = Column(String(128), nullable=True)
    categorias_de_despesa = Column(JSON, nullable=True)
    primeira_movimentacao = Column(DateTime, nullable=True)
    ultima_movimentacao = Column(DateTime, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
