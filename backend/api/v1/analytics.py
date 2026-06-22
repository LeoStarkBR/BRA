from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, List

from database.connection import get_session
from backend.services.analytics_service import AnalyticsService

router = APIRouter(prefix="/analytics", tags=["analytics"])
analytics_service = AnalyticsService()

@router.get("/indicators", response_model=Dict[str, Any])
async def get_attention_indicators(politician_id: int, year: int = None, db: AsyncSession = Depends(get_session)):
    """
    Retorna o Score de Atenção e métricas específicas (Concentração, Crescimento Z-score, Geográfico)
    para um parlamentar. O sistema não utiliza termos como fraude ou corrupção, apenas anomalias estatísticas.
    """
    try:
        return await analytics_service.get_attention_indicators(db, politician_id, year=year)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/network/centrality", response_model=Dict[str, Any])
async def get_network_centrality():
    """
    Executa PageRank e retorna os nós (parlamentares ou fornecedores) mais centrais da rede.
    """
    try:
        return await analytics_service.run_centrality()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/network/communities", response_model=Dict[str, Any])
async def get_network_communities():
    """
    Executa o algoritmo de Louvain para detectar clusters naturais de políticos e fornecedores.
    """
    try:
        return await analytics_service.run_louvain()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/suppliers/recurrence", response_model=List[Dict[str, Any]])
async def get_suppliers_recurrence():
    """
    Lista fornecedores que prestam serviço para múltiplos parlamentares simultaneamente.
    """
    try:
        return await analytics_service.get_global_recurrence()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
