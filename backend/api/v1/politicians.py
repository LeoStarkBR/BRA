"""API routes for politicians (v1)."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_session
from backend.repositories.politician_repository import PoliticianRepository
from backend.services.politician_service import PoliticianService
from backend.schemas.politician import PoliticianList, PoliticianRead
from backend.repositories.expense_repository import ExpenseRepository
from backend.services.expense_service import ExpenseService
from backend.schemas.expense import ExpenseList, ExpenseRead
from backend.repositories.attendance_repository import AttendanceRepository
from backend.services.attendance_service import AttendanceService
from backend.schemas.attendance import AttendanceList, AttendanceRead
from backend.repositories.vote_repository import VoteRepository
from backend.services.vote_service import VoteService
from backend.schemas.vote import VoteList, VoteRead
from backend.repositories.bill_repository import BillRepository
from backend.services.bill_service import BillService
from backend.schemas.bill import BillList, BillRead

router = APIRouter()


@router.get("/summary")
async def get_summary(session: AsyncSession = Depends(get_session)):
    """Retrieve global summary counts for dashboard widgets."""
    from sqlalchemy import select, func
    from database.models.politician import Politician
    from database.models.expense import Expense
    from database.models.bill import Bill
    from database.models.attendance import Attendance

    politicians_count = (await session.execute(select(func.count(Politician.id)))).scalar_one() or 0
    expenses_sum = (await session.execute(select(func.sum(Expense.valor)))).scalar_one() or 0.0
    bills_count = (await session.execute(select(func.count(Bill.id)))).scalar_one() or 0
    attendance_count = (await session.execute(select(func.count(Attendance.id)))).scalar_one() or 0

    return {
        "total_politicians": politicians_count,
        "total_expenses": float(expenses_sum),
        "total_bills": bills_count,
        "total_attendance": attendance_count,
    }

@router.get("/summary/states")
async def get_summary_states(session: AsyncSession = Depends(get_session)):
    """Retrieve total expenses grouped by politician state."""
    from sqlalchemy import select, func
    from database.models.politician import Politician
    from database.models.expense import Expense

    stmt = (
        select(Politician.estado, func.sum(Expense.valor))
        .join(Expense, Expense.politician_id == Politician.id)
        .where(Politician.estado != None)
        .group_by(Politician.estado)
    )
    result = await session.execute(stmt)
    
    state_expenses = {}
    for row in result.all():
        estado = row[0]
        valor = float(row[1]) if row[1] else 0.0
        state_expenses[estado] = valor
        
    return state_expenses


@router.get("/politicians", response_model=PoliticianList)
async def list_politicians(
    page: int = Query(1, ge=1), 
    size: int = Query(20, ge=1, le=100), 
    casa: Optional[str] = Query(None, description="CAMARA ou SENADO"),
    nome: Optional[str] = None,
    partido: Optional[str] = None,
    estado: Optional[str] = None,
    order_by: Optional[str] = None,
    session: AsyncSession = Depends(get_session)
):
    """List politicians with pagination and optional house filter."""
    repo = PoliticianRepository(session)
    service = PoliticianService(repo)
    items, total = await service.list_politicians(
        page=page, size=size, casa=casa, nome=nome, partido=partido, estado=estado, order_by=order_by
    )
    return PoliticianList(items=items, total=total, page=page, size=size)


@router.get("/politicians/{politician_id}", response_model=PoliticianRead)
async def get_politician(politician_id: int, session: AsyncSession = Depends(get_session)):
    """Retrieve a politician by id, using Redis caching via CacheService."""
    from backend.services.cache_service import CacheService
    from backend.core.config import settings

    cache = CacheService(getattr(settings, 'redis_url', None))
    cache_key = f"politician:{politician_id}"
    try:
        cached = await cache.get(cache_key)
        if cached:
            return PoliticianRead.model_validate(cached)
    except Exception:
        # cache failures are non-fatal
        pass

    repo = PoliticianRepository(session)
    service = PoliticianService(repo)
    item = await service.get_politician(politician_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Politician not found")

    try:
        await cache.set(cache_key, item.model_dump(), ttl=3600)
    except Exception:
        pass
    return item


@router.get("/politicians/{politician_id}/expenses", response_model=ExpenseList)
async def list_politician_expenses(politician_id: int, page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=200), year: Optional[int] = Query(None), month: Optional[int] = Query(None), category: Optional[str] = Query(None), session: AsyncSession = Depends(get_session)):
    """List expenses for a politician with optional filters."""
    offset = (page - 1) * size
    repo = ExpenseRepository(session)
    service = ExpenseService(repo)
    items, total = await service.list_by_politician(politician_id=politician_id, offset=offset, limit=size, year=year, month=month, category=category)
    return ExpenseList(items=[ExpenseRead.model_validate(i) for i in items], total=total, page=page, size=size)


@router.get("/politicians/{politician_id}/attendance", response_model=AttendanceList)
async def list_politician_attendance(politician_id: int, page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=200), year: Optional[int] = Query(None), session: AsyncSession = Depends(get_session)):
    """List attendance for a politician."""
    offset = (page - 1) * size
    repo = AttendanceRepository(session)
    service = AttendanceService(repo)
    items, total = await service.list_by_politician(politician_id=politician_id, offset=offset, limit=size, year=year)
    return AttendanceList(items=[AttendanceRead.model_validate(i) for i in items], total=total, page=page, size=size)


@router.get("/politicians/{politician_id}/votes", response_model=VoteList)
async def list_politician_votes(politician_id: int, page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=200), year: Optional[int] = Query(None), session: AsyncSession = Depends(get_session)):
    """List votes for a politician."""
    offset = (page - 1) * size
    repo = VoteRepository(session)
    service = VoteService(repo)
    items, total = await service.list_by_politician(politician_id=politician_id, offset=offset, limit=size, year=year)
    return VoteList(items=[VoteRead.model_validate(i) for i in items], total=total, page=page, size=size)


@router.get("/politicians/{politician_id}/bills", response_model=BillList)
async def list_politician_bills(politician_id: int, page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=200), year: Optional[int] = Query(None), session: AsyncSession = Depends(get_session)):
    """List bills authored by a politician."""
    offset = (page - 1) * size
    repo = BillRepository(session)
    service = BillService(repo)
    items, total = await service.list_by_politician(politician_id=politician_id, offset=offset, limit=size, year=year)
    return BillList(items=[BillRead.model_validate(i) for i in items], total=total, page=page, size=size)
