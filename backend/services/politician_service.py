"""Business logic for politicians."""
from typing import Tuple, Optional
from backend.repositories.politician_repository import PoliticianRepository
from backend.schemas.politician import PoliticianRead


class PoliticianService:
    def __init__(self, repo: PoliticianRepository) -> None:
        self.repo = repo

    async def list_politicians(self, page: int = 1, size: int = 20, casa: str = None, nome: str = None, partido: str = None, estado: str = None, order_by: str = None) -> Tuple[list[PoliticianRead], int]:
        offset = (page - 1) * size
        items, total = await self.repo.list(offset=offset, limit=size, casa=casa, nome=nome, partido=partido, estado=estado, order_by=order_by)
        return [PoliticianRead.model_validate(item) for item in items], total

    async def get_politician(self, politician_id: int) -> Optional[PoliticianRead]:
        item = await self.repo.get_by_id(politician_id)
        if item is None:
            return None
        return PoliticianRead.model_validate(item)
