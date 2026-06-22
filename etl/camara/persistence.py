"""Persistence helpers for Camara ETL."""
from typing import Iterable
from sqlalchemy.ext.asyncio import AsyncSession
from database.models.politician import Politician


async def persist_deputados(session: AsyncSession, items: Iterable[dict]) -> int:
    """Persist a list of mapped deputados into DB using merge (upsert). Returns number persisted."""
    count = 0
    for data in items:
        # create model instance and merge to support upsert by primary key
        obj = Politician(**data)
        await session.merge(obj)
        count += 1
    await session.commit()
    return count
