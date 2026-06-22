"""Repository for expenses."""
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from database.models.expense import Expense


class ExpenseRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list(self, offset: int = 0, limit: int = 20):
        stmt = select(Expense).offset(offset).limit(limit)
        total_stmt = select(func.count()).select_from(Expense)
        result = await self.session.execute(stmt)
        items = result.scalars().all()
        total = (await self.session.execute(total_stmt)).scalar_one()
        return items, int(total)

    async def list_by_politician(self, politician_id: int, offset: int = 0, limit: int = 20, year: Optional[int] = None, month: Optional[int] = None, category: Optional[str] = None):
        stmt = select(Expense).where(Expense.politician_id == politician_id)
        total_stmt = select(func.count()).select_from(Expense).where(Expense.politician_id == politician_id)
        if year is not None:
            stmt = stmt.where(Expense.ano == year)
            total_stmt = total_stmt.where(Expense.ano == year)
        if month is not None:
            stmt = stmt.where(Expense.mes == month)
            total_stmt = total_stmt.where(Expense.mes == month)
        if category is not None:
            stmt = stmt.where(Expense.categoria == category)
            total_stmt = total_stmt.where(Expense.categoria == category)
        stmt = stmt.offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        items = result.scalars().all()
        total = (await self.session.execute(total_stmt)).scalar_one()
        return items, int(total)

    async def create(self, data: dict):
        obj = Expense(**data)
        self.session.add(obj)
        await self.session.commit()
        await self.session.refresh(obj)
        return obj

    async def update(self, id: int, data: dict):
        obj = await self.get_by_id(id)
        if obj is None:
            return None
        for k, v in data.items():
            setattr(obj, k, v)
        self.session.add(obj)
        await self.session.commit()
        await self.session.refresh(obj)
        return obj

    async def delete(self, id: int) -> bool:
        obj = await self.get_by_id(id)
        if obj is None:
            return False
        await self.session.delete(obj)
        await self.session.commit()
        return True

    async def get_by_id(self, id: int):
        stmt = select(Expense).where(Expense.id == id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
