"""Database helpers using SQLAlchemy 2 (async)."""
from typing import AsyncIterator
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base

from backend.core.config import settings

DATABASE_URL = str(settings.database_url)

engine = create_async_engine(DATABASE_URL, echo=False)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()


async def get_session() -> AsyncIterator[AsyncSession]:
    """Yield SQLAlchemy async session."""
    async with AsyncSessionLocal() as session:
        yield session

# Import all models to register them on Base.metadata
from database.models.politician import Politician
from database.models.company import Company
from database.models.expense import Expense
from database.models.attendance import Attendance
from database.models.bill import Bill
from database.models.vote import Vote
from database.models.alert import Alert
