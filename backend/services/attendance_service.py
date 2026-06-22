"""Business logic for attendance."""
from typing import Tuple, Optional
from backend.repositories.attendance_repository import AttendanceRepository
from backend.schemas.attendance import AttendanceRead


class AttendanceService:
    def __init__(self, repo: AttendanceRepository) -> None:
        self.repo = repo

    async def list_by_politician(self, politician_id: int, offset: int = 0, limit: int = 20, year: Optional[int] = None) -> Tuple[list[AttendanceRead], int]:
        items, total = await self.repo.list_by_politician(politician_id=politician_id, offset=offset, limit=limit, year=year)
        return [AttendanceRead.model_validate(i) for i in items], total

    async def get_attendance(self, attendance_id: int) -> Optional[AttendanceRead]:
        item = await self.repo.get_by_id(attendance_id)
        if item is None:
            return None
        return AttendanceRead.model_validate(item)
