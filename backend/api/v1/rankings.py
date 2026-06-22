"""API routes for computed rankings."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_session
from backend.repositories.ranking_repository import RankingRepository
from backend.services.ranking_service import RankingService
from backend.schemas.ranking import RankingsResponse
from backend.services.cache_service import CacheService
from backend.core.config import settings

router = APIRouter()


@router.get("/rankings", response_model=RankingsResponse)
async def get_rankings(limit: int = Query(10, ge=1, le=100), session: AsyncSession = Depends(get_session)):
    cache = CacheService(getattr(settings, 'redis_url', None))
    cache_key = f"rankings:global:l{limit}"
    cached = await cache.get(cache_key)
    if cached:
        return RankingsResponse(**cached)

    repo = RankingRepository(session)
    service = RankingService(repo)
    maiores_gastos = await service.maiores_gastos(limit=limit)
    mais_presentes = await service.mais_presentes(limit=limit)
    mais_projetos = await service.mais_projetos(limit=limit)
    maior_patrimonio = await service.maior_patrimonio(limit=limit)
    payload = { 'maiores_gastos': maiores_gastos, 'mais_presentes': mais_presentes, 'mais_projetos': mais_projetos, 'maior_patrimonio': maior_patrimonio }

    try:
        await cache.set(cache_key, payload, ttl=3600)
    except Exception:
        pass

    return RankingsResponse(**payload)
