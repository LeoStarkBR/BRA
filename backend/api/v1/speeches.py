from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Any, Optional, Dict
from database.connection import get_session
from database.models.speech import Speech

router = APIRouter(prefix="/speeches", tags=["speeches"])

@router.get("/", response_model=Dict[str, Any])
async def list_speeches(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=100),
    politician_id: Optional[int] = None,
    ano: Optional[int] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_session)
):
    stmt = select(Speech)
    if politician_id:
        stmt = stmt.where(Speech.politician_id == politician_id)
    if casa:
        stmt = stmt.where(Speech.casa == casa)
    
    stmt = stmt.offset(skip).limit(limit)
    res = await db.execute(stmt)
    return res.scalars().all()
