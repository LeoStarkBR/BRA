"""Business logic for votes."""
from typing import Tuple, Optional
from backend.repositories.vote_repository import VoteRepository
from backend.schemas.vote import VoteRead


class VoteService:
    def __init__(self, repo: VoteRepository) -> None:
        self.repo = repo

    async def list_by_politician(self, politician_id: int, offset: int = 0, limit: int = 20, year: Optional[int] = None) -> Tuple[list[VoteRead], int]:
        items, total = await self.repo.list_by_politician(politician_id=politician_id, offset=offset, limit=limit, year=year)
        return [VoteRead.model_validate(i) for i in items], total

    async def get_vote(self, vote_id: int) -> Optional[VoteRead]:
        item = await self.repo.get_by_id(vote_id)
        if item is None:
            return None
        return VoteRead.model_validate(item)
