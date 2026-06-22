"""API routes for expenses CRUD."""
from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_session
from backend.repositories.expense_repository import ExpenseRepository
from backend.services.expense_service import ExpenseService
from backend.schemas.expense import ExpenseList, ExpenseRead
from backend.schemas.expense_in import ExpenseCreate, ExpenseUpdate

router = APIRouter()


@router.get("/expenses", response_model=ExpenseList)
async def list_expenses(page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=200), session: AsyncSession = Depends(get_session)):
    offset = (page - 1) * size
    repo = ExpenseRepository(session)
    service = ExpenseService(repo)
    items, total = await service.repo.list(offset=offset, limit=size)
    return ExpenseList(items=[ExpenseRead.model_validate(i) for i in items], total=total, page=page, size=size)


@router.get("/expenses/{expense_id}", response_model=ExpenseRead)
async def get_expense(expense_id: int, session: AsyncSession = Depends(get_session)):
    repo = ExpenseRepository(session)
    service = ExpenseService(repo)
    item = await service.get_expense(expense_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return item


@router.post("/expenses", response_model=ExpenseRead, status_code=201)
async def create_expense(payload: ExpenseCreate, session: AsyncSession = Depends(get_session)):
    repo = ExpenseRepository(session)
    obj = await repo.create(payload.model_dump())
    return ExpenseRead.model_validate(obj)


@router.put("/expenses/{expense_id}", response_model=ExpenseRead)
async def update_expense(expense_id: int, payload: ExpenseUpdate, session: AsyncSession = Depends(get_session)):
    repo = ExpenseRepository(session)
    obj = await repo.update(expense_id, payload.model_dump(exclude_none=True))
    if obj is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return ExpenseRead.model_validate(obj)


@router.delete("/expenses/{expense_id}", status_code=204)
async def delete_expense(expense_id: int, session: AsyncSession = Depends(get_session)):
    repo = ExpenseRepository(session)
    ok = await repo.delete(expense_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Expense not found")
    return None
