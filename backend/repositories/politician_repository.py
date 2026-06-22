"""Repository layer for politician persistence."""
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from database.models.politician import Politician


class PoliticianRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def list(self, offset: int = 0, limit: int = 20, casa: str = None, nome: str = None, partido: str = None, estado: str = None, order_by: str = None):
        stmt = select(Politician)
        
        if casa:
            stmt = stmt.where(Politician.tipo_parlamentar == ("SENATOR" if casa.upper() == "SENADO" else "FEDERAL_DEPUTY"))
        if nome:
            stmt = stmt.where(func.lower(Politician.nome).like(f"%{nome.lower()}%"))
        if partido:
            stmt = stmt.where(Politician.partido == partido)
        if estado:
            stmt = stmt.where(Politician.estado == estado)
            
        if order_by == "patrimonio":
            stmt = stmt.order_by(Politician.patrimonio.desc().nulls_last())
        else:
            stmt = stmt.order_by(Politician.nome.asc())
            
        total_stmt = select(func.count()).select_from(stmt.subquery())
        
        stmt = stmt.offset(offset).limit(limit)
        
        result = await self.session.execute(stmt)
        items = result.scalars().all()
        total = (await self.session.execute(total_stmt)).scalar_one()
        return items, int(total)

    async def get_by_id(self, politician_id: int):
        stmt = select(Politician).where(Politician.id == politician_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()
