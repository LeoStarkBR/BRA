"""Business logic for expenses."""
from typing import Tuple, Optional
from backend.repositories.expense_repository import ExpenseRepository
from backend.schemas.expense import ExpenseRead


class ExpenseService:
    def __init__(self, repo: ExpenseRepository) -> None:
        self.repo = repo

    async def list_by_politician(self, politician_id: int, offset: int = 0, limit: int = 20, year: Optional[int] = None, month: Optional[int] = None, category: Optional[str] = None) -> Tuple[list[ExpenseRead], int]:
        items, total = await self.repo.list_by_politician(politician_id=politician_id, offset=offset, limit=limit, year=year, month=month, category=category)
        return [ExpenseRead.model_validate(i) for i in items], total

    async def get_expense(self, expense_id: int) -> Optional[ExpenseRead]:
        item = await self.repo.get_by_id(expense_id)
        if item is None:
            return None
        return ExpenseRead.model_validate(item)
