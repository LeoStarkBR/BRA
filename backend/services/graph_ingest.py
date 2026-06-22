"""Graph ingestion utilities: create nodes and relationships from relational data."""
from typing import AsyncIterator
from sqlalchemy.ext.asyncio import AsyncSession
from backend.services.graph_service import GraphService
from database.models.politician import Politician
from database.models.company import Company


class GraphIngest:
    def __init__(self, neo4j_client=None):
        self.graph = GraphService(neo4j_client)

    async def ingest_politicians(self, session: AsyncSession) -> int:
        stmt = await session.execute('SELECT * FROM politicians')
        rows = stmt.fetchall()
        count = 0
        for r in rows:
            pol = dict(r._mapping) if hasattr(r, '_mapping') else dict(r)
            await self.graph.upsert_politician(pol)
            count += 1
        return count

    async def ingest_companies(self, session: AsyncSession) -> int:
        stmt = await session.execute('SELECT * FROM companies')
        rows = stmt.fetchall()
        count = 0
        for r in rows:
            comp = dict(r._mapping) if hasattr(r, '_mapping') else dict(r)
            await self.graph.upsert_company(comp)
            count += 1
        return count

    async def ingest_expenses(self, session: AsyncSession) -> int:
        from etl.normalization.company import categorize_expense
        stmt = await session.execute('SELECT * FROM expenses')
        rows = stmt.fetchall()
        count = 0
        for r in rows:
            exp = dict(r._mapping) if hasattr(r, '_mapping') else dict(r)
            if exp.get('politician_id') and exp.get('cnpj'):
                await self.graph.add_spent_at(exp['politician_id'], exp['cnpj'], exp.get('valor', 0.0))
            count += 1
        return count

    async def queue_brasilapi_enrichment(self, session: AsyncSession):
        """Placeholder for queuing BrasilAPI tasks via Celery."""
        # This would select CNPJs from companies without QSA and send to Celery.
        pass
