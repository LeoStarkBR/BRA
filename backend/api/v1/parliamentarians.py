from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_session
from backend.services.parliamentarian_service import ParliamentarianService
from backend.schemas.parliamentarian import ParliamentarianProfileResponse

router = APIRouter()

@router.get("/{politician_id}", response_model=ParliamentarianProfileResponse)
async def get_parliamentarian_profile(
    politician_id: int, 
    year: int = Query(2026, description="Year to filter activities"),
    session: AsyncSession = Depends(get_session)
):
    """Retrieve an enriched, comprehensive profile of a parliamentarian using real-time sync."""
    from backend.services.cache_service import CacheService
    from backend.core.config import settings

    cache = CacheService(getattr(settings, 'redis_url', None))
    cache_key = f"parliamentarian_profile:{politician_id}:{year}"
    
    try:
        cached = await cache.get(cache_key)
        if cached:
            return ParliamentarianProfileResponse.model_validate(cached)
    except Exception:
        pass

    service = ParliamentarianService(session)
    profile = await service.get_parliamentarian_profile(politician_id, year)
    
    if not profile:
        raise HTTPException(status_code=404, detail="Parliamentarian not found")
        
    try:
        await cache.set(cache_key, profile.model_dump(mode='json'), ttl=86400) # 24 hours
    except Exception:
        pass
        
    return profile
