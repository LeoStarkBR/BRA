from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Any, Dict, Optional
from database.connection import get_session
from database.models.amendment import Amendment

router = APIRouter(prefix="/amendments", tags=["amendments"])

@router.get("/", response_model=Dict[str, Any])
async def list_amendments(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=100),
    politician_id: Optional[int] = None,
    estado: str = None,
    ano: Optional[int] = None,
    db: AsyncSession = Depends(get_session)
):
    stmt = select(Amendment)
    if politician_id:
        stmt = stmt.where(Amendment.politician_id == politician_id)
    if estado:
        stmt = stmt.where(Amendment.estado == estado)
    if ano:
        stmt = stmt.where(Amendment.ano == ano)
    
    stmt = stmt.offset(skip).limit(limit)
    res = await db.execute(stmt)
    return res.scalars().all()
