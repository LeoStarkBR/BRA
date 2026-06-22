"""API route for global search."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_session
from database.models.politician import Politician
from database.models.company import Company
from database.models.bill import Bill
from backend.schemas.search import SearchResponse, SearchItem

router = APIRouter()


@router.get("/search", response_model=SearchResponse)
async def search(q: str = Query(..., min_length=1), page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100), session: AsyncSession = Depends(get_session)):
    offset = (page - 1) * size
    items = []

    # politicians
    stmt = select(Politician).where(Politician.nome.ilike(f"%{q}%"))
    res = await session.execute(stmt.offset(offset).limit(size))
    for p in res.scalars().all():
        items.append(SearchItem(type="politician", id=p.id, title=p.nome, subtitle=getattr(p, "partido", None)))

    # companies
    stmt = select(Company).where(Company.nome.ilike(f"%{q}%") | (Company.cnpj == q))
    res = await session.execute(stmt.offset(offset).limit(size))
    for c in res.scalars().all():
        items.append(SearchItem(type="company", id=c.id, title=c.nome, subtitle=getattr(c, "cnpj", None)))

    # bills
    stmt = select(Bill).where(Bill.numero.ilike(f"%{q}%") | Bill.ementa.ilike(f"%{q}%"))
    res = await session.execute(stmt.offset(offset).limit(size))
    for b in res.scalars().all():
        items.append(SearchItem(type="bill", id=b.id, title=getattr(b, "numero", None) or getattr(b, "ementa", ""), subtitle=getattr(b, "status", None)))

    return SearchResponse(items=items)
