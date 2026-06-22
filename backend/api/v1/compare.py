"""API route for compare endpoint."""
from typing import List
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_session
from backend.services.compare_service import CompareService
from backend.schemas.compare import CompareResponse

router = APIRouter()


@router.get("/compare", response_model=CompareResponse)
async def compare(politician_ids: List[int] = Query(..., alias="ids"), session: AsyncSession = Depends(get_session)):
    """Compare up to 5 politicians."""
    if len(politician_ids) > 5:
        raise HTTPException(status_code=400, detail="Max 5 politicians allowed")
    service = CompareService(session)
    items = await service.compare(politician_ids)
    return CompareResponse(items=items)
