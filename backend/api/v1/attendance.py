"""API routes for attendance CRUD."""
from fastapi import APIRouter, Depends, Query, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_session
from backend.repositories.attendance_repository import AttendanceRepository
from backend.services.attendance_service import AttendanceService
from backend.schemas.attendance import AttendanceList, AttendanceRead
from backend.schemas.attendance_in import AttendanceCreate, AttendanceUpdate

router = APIRouter()


@router.get("/attendance", response_model=AttendanceList)
async def list_attendance(page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=200), session: AsyncSession = Depends(get_session)):
    offset = (page - 1) * size
    repo = AttendanceRepository(session)
    items, total = await repo.list(offset=offset, limit=size)
    return AttendanceList(items=[AttendanceRead.model_validate(i) for i in items], total=total, page=page, size=size)


@router.get("/attendance/{attendance_id}", response_model=AttendanceRead)
async def get_attendance(attendance_id: int, session: AsyncSession = Depends(get_session)):
    repo = AttendanceRepository(session)
    item = await repo.get_by_id(attendance_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Attendance not found")
    return AttendanceRead.model_validate(item)


@router.post("/attendance", response_model=AttendanceRead, status_code=201)
async def create_attendance(payload: AttendanceCreate, session: AsyncSession = Depends(get_session)):
    repo = AttendanceRepository(session)
    obj = await repo.create(payload.model_dump())
    return AttendanceRead.model_validate(obj)


@router.put("/attendance/{attendance_id}", response_model=AttendanceRead)
async def update_attendance(attendance_id: int, payload: AttendanceUpdate, session: AsyncSession = Depends(get_session)):
    repo = AttendanceRepository(session)
    obj = await repo.update(attendance_id, payload.model_dump(exclude_none=True))
    if obj is None:
        raise HTTPException(status_code=404, detail="Attendance not found")
    return AttendanceRead.model_validate(obj)


@router.delete("/attendance/{attendance_id}", status_code=204)
async def delete_attendance(attendance_id: int, session: AsyncSession = Depends(get_session)):
    repo = AttendanceRepository(session)
    ok = await repo.delete(attendance_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Attendance not found")
    return None
