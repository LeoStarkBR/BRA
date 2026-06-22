"""Business logic to format rankings for API responses."""
from typing import List
from backend.repositories.ranking_repository import RankingRepository
from backend.schemas.ranking import RankingItem


class RankingService:
    def __init__(self, repo: RankingRepository) -> None:
        self.repo = repo

    async def maiores_gastos(self, limit: int = 10) -> List[RankingItem]:
        rows = await self.repo.top_spenders(limit=limit)
        items = []
        for politician, total in rows:
            items.append(RankingItem(politician_id=politician.id, nome=politician.nome, partido=getattr(politician, "partido", None), value=float(total)))
        return items

    async def mais_presentes(self, limit: int = 10) -> List[RankingItem]:
        rows = await self.repo.top_presence(limit=limit)
        items = []
        for politician, cnt in rows:
            items.append(RankingItem(politician_id=politician.id, nome=politician.nome, partido=getattr(politician, "partido", None), value=int(cnt)))
        return items

    async def mais_projetos(self, limit: int = 10) -> List[RankingItem]:
        rows = await self.repo.top_projects(limit=limit)
        items = []
        for politician, cnt in rows:
            items.append(RankingItem(politician_id=politician.id, nome=politician.nome, partido=getattr(politician, "partido", None), value=int(cnt)))
        return items

    async def maior_patrimonio(self, limit: int = 10) -> List[RankingItem]:
        rows = await self.repo.top_patrimony(limit=limit)
        items = []
        for politician, patrimonio in rows:
            val = patrimonio if patrimonio is not None else 0.0
            items.append(RankingItem(politician_id=politician.id, nome=politician.nome, partido=getattr(politician, "partido", None), value=float(val)))
        return items
