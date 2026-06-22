"""Background tasks to refresh cache (used by Celery or manual invocation)."""
import asyncio
from database.connection import AsyncSessionLocal
from backend.repositories.ranking_repository import RankingRepository
from backend.services.ranking_service import RankingService
from backend.services.cache_service import CacheService
from backend.core.config import settings

async def refresh_rankings():
    async with AsyncSessionLocal() as session:
        repo = RankingRepository(session)
        service = RankingService(repo)
        cache = CacheService(getattr(settings, 'redis_url', None))
        melhores = await service.maiores_gastos(limit=50)
        presentes = await service.mais_presentes(limit=50)
        projetos = await service.mais_projetos(limit=50)
        patrimonio = await service.maior_patrimonio(limit=50)
        payload = { 'maiores_gastos': melhores, 'mais_presentes': presentes, 'mais_projetos': projetos, 'maior_patrimonio': patrimonio }
        await cache.set('rankings:global:l50', payload, ttl=3600)

if __name__ == '__main__':
    asyncio.run(refresh_rankings())
