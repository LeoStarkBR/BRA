from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Any, Dict, Optional
from database.connection import get_session
from database.models.politician import Politician

router = APIRouter(prefix="/deputies", tags=["deputies"])

@router.get("/", response_model=Dict[str, Any])
async def list_deputies(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, le=100),
    estado: Optional[str] = None,
    partido: Optional[str] = None,
    search: Optional[str] = None,
    db: AsyncSession = Depends(get_session)
):
    stmt = select(Politician).where(Politician.tipo_parlamentar == "FEDERAL_DEPUTY")
    if estado:
        stmt = stmt.where(Politician.estado == estado)
    if partido:
        stmt = stmt.where(Politician.partido == partido)
    
    stmt = stmt.offset(skip).limit(limit)
    res = await db.execute(stmt)
    return res.scalars().all()
