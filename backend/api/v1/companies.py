"""API routes for companies (v1)."""
from typing import Optional
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_session
from backend.repositories.company_repository import CompanyRepository
from backend.services.company_service import CompanyService
from backend.schemas.company import CompanyList, CompanyRead, CompanyCreate, CompanyUpdate

router = APIRouter()


@router.get("/companies", response_model=CompanyList)
async def list_companies(
    page: int = Query(1, ge=1), 
    size: int = Query(20, ge=1, le=200), 
    q: Optional[str] = Query(None), 
    order_by: Optional[str] = Query(None),
    session: AsyncSession = Depends(get_session)
):
    """List companies, optional search by name or cnpj, sort by total_recebido_desc."""
    offset = (page - 1) * size
    repo = CompanyRepository(session)
    items, total = await repo.list(offset=offset, limit=size, q=q, order_by=order_by)
    return CompanyList(items=[CompanyRead.model_validate(i) for i in items], total=total, page=page, size=size)


@router.get("/companies/{company_id}", response_model=CompanyRead)
async def get_company(company_id: int, session: AsyncSession = Depends(get_session)):
    repo = CompanyRepository(session)
    item = await repo.get_by_id(company_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return CompanyRead.model_validate(item)


@router.post("/companies", response_model=CompanyRead, status_code=201)
async def create_company(payload: CompanyCreate, session: AsyncSession = Depends(get_session)):
    repo = CompanyRepository(session)
    obj = await repo.create(payload.model_dump())
    return CompanyRead.model_validate(obj)


@router.put("/companies/{company_id}", response_model=CompanyRead)
async def update_company(company_id: int, payload: CompanyUpdate, session: AsyncSession = Depends(get_session)):
    repo = CompanyRepository(session)
    obj = await repo.update(company_id, payload.model_dump(exclude_none=True))
    if obj is None:
        raise HTTPException(status_code=404, detail="Company not found")
    return CompanyRead.model_validate(obj)


@router.delete("/companies/{company_id}", status_code=204)
async def delete_company(company_id: int, session: AsyncSession = Depends(get_session)):
    repo = CompanyRepository(session)
    ok = await repo.delete(company_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Company not found")
    return None
