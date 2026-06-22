"""Neo4j async helper with graceful fallback and simple query helper."""
from typing import Optional, Any, List

try:
    from neo4j import AsyncGraphDatabase
except Exception:  # pragma: no cover
    AsyncGraphDatabase = None

from backend.core.config import settings


class Neo4jClient:
    def __init__(self, uri: Optional[str] = None, user: Optional[str] = None, password: Optional[str] = None):
        self.uri = uri or settings.neo4j_url
        self.user = user or settings.neo4j_user
        self.password = password or settings.neo4j_password
        self._driver = None

    async def _ensure(self):
        if AsyncGraphDatabase is None:
            raise RuntimeError("neo4j driver not installed")
        if self._driver is None:
            self._driver = AsyncGraphDatabase.driver(
                self.uri, 
                auth=(self.user, self.password),
                max_connection_pool_size=200,
                connection_acquisition_timeout=60.0
            )

    async def run(self, cypher: str, params: Optional[dict] = None) -> List[dict]:
        await self._ensure()
        async with self._driver.session() as session:
            result = await session.run(cypher, params or {})
            records = []
            async for r in result:
                records.append(r.data())
            return records

    async def close(self):
        if self._driver:
            await self._driver.close()


_neo4j_client: Optional[Neo4jClient] = None


def get_neo4j(uri: Optional[str] = None, user: Optional[str] = None, password: Optional[str] = None) -> Neo4jClient:
    global _neo4j_client
    if _neo4j_client is None:
        _neo4j_client = Neo4jClient(uri=uri, user=user, password=password)
    return _neo4j_client
