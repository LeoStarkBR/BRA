"""API routes for bills CRUD."""
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_session
from backend.repositories.bill_repository import BillRepository
from backend.services.bill_service import BillService
from backend.schemas.bill import BillList, BillRead
from backend.schemas.bill_in import BillCreate, BillUpdate

router = APIRouter()


@router.get("/bills", response_model=BillList)
async def list_bills(page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=200), session: AsyncSession = Depends(get_session)):
    offset = (page - 1) * size
    repo = BillRepository(session)
    items, total = await repo.list(offset=offset, limit=size)
    return BillList(items=[BillRead.model_validate(i) for i in items], total=total, page=page, size=size)


@router.get("/bills/{bill_id}", response_model=BillRead)
async def get_bill(bill_id: int, session: AsyncSession = Depends(get_session)):
    repo = BillRepository(session)
    item = await repo.get_by_id(bill_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Bill not found")
    return BillRead.model_validate(item)


@router.post("/bills", response_model=BillRead, status_code=201)
async def create_bill(payload: BillCreate, session: AsyncSession = Depends(get_session)):
    repo = BillRepository(session)
    obj = await repo.create(payload.model_dump())
    return BillRead.model_validate(obj)


@router.put("/bills/{bill_id}", response_model=BillRead)
async def update_bill(bill_id: int, payload: BillUpdate, session: AsyncSession = Depends(get_session)):
    repo = BillRepository(session)
    obj = await repo.update(bill_id, payload.model_dump(exclude_none=True))
    if obj is None:
        raise HTTPException(status_code=404, detail="Bill not found")
    return BillRead.model_validate(obj)


@router.delete("/bills/{bill_id}", status_code=204)
async def delete_bill(bill_id: int, session: AsyncSession = Depends(get_session)):
    repo = BillRepository(session)
    ok = await repo.delete(bill_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Bill not found")
    return None
