"""Repository for companies."""
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from database.models.company import Company


class CompanyRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list(self, offset: int = 0, limit: int = 20, q: str = None, order_by: str = None):
        from database.models.expense import Expense
        from sqlalchemy import func, or_, desc
        
        stmt = select(
            Company,
            func.coalesce(func.sum(Expense.valor), 0).label("total_recebido")
        ).outerjoin(
            Expense, Company.cnpj == Expense.cnpj
        ).group_by(Company.id)

        total_stmt = select(func.count()).select_from(Company)

        if q:
            term = f"%{q}%"
            stmt = stmt.filter(or_(Company.nome.ilike(term), Company.cnpj.ilike(term)))
            total_stmt = total_stmt.filter(or_(Company.nome.ilike(term), Company.cnpj.ilike(term)))

        if order_by == "total_recebido_desc":
            stmt = stmt.order_by(desc("total_recebido"))
        else:
            stmt = stmt.order_by(Company.nome)

        stmt = stmt.offset(offset).limit(limit)
        
        result = await self.session.execute(stmt)
        items = []
        for row in result:
            comp = row[0]
            comp.total_recebido = float(row[1])
            items.append(comp)

        total = (await self.session.execute(total_stmt)).scalar_one()
        return items, int(total)

    async def get_by_id(self, id: int):
        stmt = select(Company).where(Company.id == id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def create(self, data: dict):
        obj = Company(**data)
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
