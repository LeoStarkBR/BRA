"""API routes for votes CRUD."""
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_session
from backend.repositories.vote_repository import VoteRepository
from backend.services.vote_service import VoteService
from backend.schemas.vote import VoteList, VoteRead
from backend.schemas.vote_in import VoteCreate, VoteUpdate

router = APIRouter()


@router.get("/votes", response_model=VoteList)
async def list_votes(page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=200), session: AsyncSession = Depends(get_session)):
    offset = (page - 1) * size
    repo = VoteRepository(session)
    items, total = await repo.list(offset=offset, limit=size)
    return VoteList(items=[VoteRead.model_validate(i) for i in items], total=total, page=page, size=size)


@router.get("/votes/{vote_id}", response_model=VoteRead)
async def get_vote(vote_id: int, session: AsyncSession = Depends(get_session)):
    repo = VoteRepository(session)
    item = await repo.get_by_id(vote_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Vote not found")
    return VoteRead.model_validate(item)


@router.post("/votes", response_model=VoteRead, status_code=201)
async def create_vote(payload: VoteCreate, session: AsyncSession = Depends(get_session)):
    repo = VoteRepository(session)
    obj = await repo.create(payload.model_dump())
    return VoteRead.model_validate(obj)


@router.put("/votes/{vote_id}", response_model=VoteRead)
async def update_vote(vote_id: int, payload: VoteUpdate, session: AsyncSession = Depends(get_session)):
    repo = VoteRepository(session)
    obj = await repo.update(vote_id, payload.model_dump(exclude_none=True))
    if obj is None:
        raise HTTPException(status_code=404, detail="Vote not found")
    return VoteRead.model_validate(obj)


@router.delete("/votes/{vote_id}", status_code=204)
async def delete_vote(vote_id: int, session: AsyncSession = Depends(get_session)):
    repo = VoteRepository(session)
    ok = await repo.delete(vote_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Vote not found")
    return None
