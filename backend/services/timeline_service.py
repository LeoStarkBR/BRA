"""Service to build a merged chronological timeline for a politician."""
from typing import List, Tuple
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from database.models.expense import Expense
from database.models.attendance import Attendance
from database.models.vote import Vote
from database.models.bill import Bill
from backend.schemas.timeline import TimelineEvent


class TimelineService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def timeline(self, politician_id: int, offset: int = 0, limit: int = 50) -> Tuple[List[TimelineEvent], int]:
        items = []

        # expenses
        stmt = select(Expense).where(Expense.politician_id == politician_id).order_by(Expense.data_documento.desc())
        res = await self.session.execute(stmt.offset(0).limit(1000))
        for e in res.scalars().all():
            if e.data_documento:
                items.append(TimelineEvent(date=e.data_documento, type="expense", title=f"Despesa: {e.categoria or ''}", details=f"R$ {e.valor} - {e.fornecedor or ''}"))

        # attendance
        stmt = select(Attendance).where(Attendance.politician_id == politician_id).order_by(Attendance.data.desc())
        res = await self.session.execute(stmt.offset(0).limit(1000))
        for a in res.scalars().all():
            items.append(TimelineEvent(date=a.data, type="attendance", title=f"Presença: {a.situacao}", details=None))

        # votes
        stmt = select(Vote).where(Vote.politician_id == politician_id).order_by(Vote.data.desc())
        res = await self.session.execute(stmt.offset(0).limit(1000))
        for v in res.scalars().all():
            if v.data:
                items.append(TimelineEvent(date=v.data, type="vote", title=f"Votação: {v.projeto or ''}", details=f"Voto: {v.voto or ''}"))

        # bills (use created_at fallback)
        stmt = select(Bill).where(Bill.politician_id == politician_id).order_by(Bill.created_at.desc())
        res = await self.session.execute(stmt.offset(0).limit(1000))
        for b in res.scalars().all():
            created = getattr(b, "created_at", None)
            date_val = created.date() if created else None
            if date_val:
                items.append(TimelineEvent(date=date_val, type="bill", title=f"Proposição: {b.numero or b.ementa or ''}", details=b.ementa))

        # sort descending and paginate
        items.sort(key=lambda ev: ev.date or datetime.min.date(), reverse=True)
        total = len(items)
        paged = items[offset: offset + limit]
        return paged, total
