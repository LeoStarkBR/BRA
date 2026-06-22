"""API route for politician timeline."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_session
from backend.services.timeline_service import TimelineService
from backend.schemas.timeline import TimelineList, TimelineEvent

router = APIRouter()


@router.get("/politicians/{politician_id}/timeline", response_model=TimelineList)
async def get_timeline(politician_id: int, page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=200), session: AsyncSession = Depends(get_session)):
    offset = (page - 1) * size
    service = TimelineService(session)
    items, total = await service.timeline(politician_id=politician_id, offset=offset, limit=size)
    return TimelineList(items=items, total=total, page=page, size=size)
