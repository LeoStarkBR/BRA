"""Test fixtures and FastAPI dependency override for tests."""
import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.ext.asyncio import async_sessionmaker
from database.connection import Base, get_session as real_get_session
from backend.main import app

TEST_DATABASE_URL = os.environ.get("TEST_DATABASE_URL", "sqlite+aiosqlite:///./backend/test_db.sqlite")

engine = create_async_engine(TEST_DATABASE_URL, echo=False)
TestSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

# ensure tables exist
async def _init_models():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

asyncio.get_event_loop().run_until_complete(_init_models())

async def _override_get_session():
    async with TestSessionLocal() as session:
        yield session

# override dependency
app.dependency_overrides[real_get_session] = _override_get_session
