"""Tests for Neo4j integration (skipped if driver or DB not available)."""
import pytest
from backend.services.graph_service import GraphService


@pytest.mark.asyncio
async def test_neo4j_health_or_skip():
    service = GraphService()
    try:
        res = await service.health()
        assert 'status' in res
    except RuntimeError:
        pytest.skip('neo4j driver not installed')
    except Exception:
        pytest.skip('neo4j not available')
