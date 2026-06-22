"""Business logic for companies."""
from typing import Tuple, Optional
from backend.repositories.company_repository import CompanyRepository
from backend.schemas.company import CompanyRead


class CompanyService:
    def __init__(self, repo: CompanyRepository) -> None:
        self.repo = repo

    async def list_companies(self, offset: int = 0, limit: int = 20) -> Tuple[list[CompanyRead], int]:
        items, total = await self.repo.list(offset=offset, limit=limit)
        return [CompanyRead.model_validate(i) for i in items], total

    async def get_company(self, company_id: int) -> Optional[CompanyRead]:
        item = await self.repo.get_by_id(company_id)
        if item is None:
            return None
        return CompanyRead.model_validate(item)
