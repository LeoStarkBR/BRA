"""Business logic for bills."""
from typing import Tuple, Optional
from backend.repositories.bill_repository import BillRepository
from backend.schemas.bill import BillRead


class BillService:
    def __init__(self, repo: BillRepository) -> None:
        self.repo = repo

    async def list_by_politician(self, politician_id: int, offset: int = 0, limit: int = 20, year: Optional[int] = None) -> Tuple[list[BillRead], int]:
        items, total = await self.repo.list_by_politician(politician_id=politician_id, offset=offset, limit=limit, year=year)
        return [BillRead.model_validate(i) for i in items], total

    async def get_bill(self, bill_id: int) -> Optional[BillRead]:
        item = await self.repo.get_by_id(bill_id)
        if item is None:
            return None
        return BillRead.model_validate(item)
