"""Service to compute comparison between politicians."""
from typing import List
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from database.models.politician import Politician
from database.models.expense import Expense
from database.models.attendance import Attendance
from database.models.bill import Bill
from database.models.vote import Vote
from backend.schemas.compare import CompareItem


class CompareService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def compare(self, politician_ids: List[int]) -> List[CompareItem]:
        items = []
        for pid in politician_ids:
            # politician
            stmt_pol = select(Politician).where(Politician.id == pid)
            pol_res = await self.session.execute(stmt_pol)
            pol = pol_res.scalar_one_or_none()

            # sums and counts
            total_exp_stmt = select(func.coalesce(func.sum(Expense.valor), 0)).where(Expense.politician_id == pid)
            pres_stmt = select(func.count(Attendance.id)).where(Attendance.politician_id == pid)
            proj_stmt = select(func.count(Bill.id)).where(Bill.politician_id == pid)
            vot_stmt = select(func.count(Vote.id)).where(Vote.politician_id == pid)

            total_exp = (await self.session.execute(total_exp_stmt)).scalar_one() or 0
            pres_cnt = (await self.session.execute(pres_stmt)).scalar_one() or 0
            proj_cnt = (await self.session.execute(proj_stmt)).scalar_one() or 0
            vot_cnt = (await self.session.execute(vot_stmt)).scalar_one() or 0

            if pol is None:
                nome = f"id:{pid}"
                partido = None
                patrimonio = 0.0
            else:
                nome = pol.nome
                partido = getattr(pol, "partido", None)
                patrimonio = float(getattr(pol, "patrimonio", 0) or 0.0)

            items.append(CompareItem(politician_id=pid, nome=nome, partido=partido, gastos=float(total_exp), presenca=int(pres_cnt), projetos=int(proj_cnt), votacoes=int(vot_cnt), patrimonio=float(patrimonio)))

        return items
