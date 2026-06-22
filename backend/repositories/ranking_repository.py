"""Repository queries to build rankings."""
from typing import List, Tuple
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from database.models.politician import Politician
from database.models.expense import Expense
from database.models.attendance import Attendance
from database.models.bill import Bill


class RankingRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def top_spenders(self, limit: int = 10) -> List[Tuple[Politician, float]]:
        stmt = (
            select(Politician, func.coalesce(func.sum(Expense.valor), 0).label("total"))
            .join(Expense, Expense.politician_id == Politician.id)
            .group_by(Politician.id)
            .order_by(desc("total"))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.all()

    async def top_presence(self, limit: int = 10) -> List[Tuple[Politician, int]]:
        stmt = (
            select(Politician, func.count(Attendance.id).label("presence_count"))
            .join(Attendance, Attendance.politician_id == Politician.id)
            .group_by(Politician.id)
            .order_by(desc("presence_count"))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.all()

    async def top_projects(self, limit: int = 10) -> List[Tuple[Politician, int]]:
        stmt = (
            select(Politician, func.count(Bill.id).label("projects_count"))
            .join(Bill, Bill.politician_id == Politician.id)
            .group_by(Politician.id)
            .order_by(desc("projects_count"))
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return result.all()

    async def top_patrimony(self, limit: int = 10) -> List[Tuple[Politician, float]]:
        stmt = (
            select(Politician)
            .where(Politician.patrimonio != None)
            .order_by(Politician.patrimonio.desc())
            .limit(limit)
        )
        result = await self.session.execute(stmt)
        return [(row, getattr(row, "patrimonio")) for row in result.scalars().all()]
