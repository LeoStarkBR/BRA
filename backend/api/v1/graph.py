"""API route for relationship graph query."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_session
from backend.services.graph_service import GraphService
from backend.schemas.graph import GraphResponse

router = APIRouter()


@router.get("/graph", response_model=GraphResponse)
async def get_graph(
    politician_id: Optional[int] = Query(None, alias="politician_id"),
    party: Optional[str] = Query(None, description="Filter by politician party"),
    state: Optional[str] = Query(None, description="Filter by politician state"),
    category: Optional[str] = Query(None, description="Filter by expense category"),
    minimum_value: Optional[float] = Query(None, description="Filter edges with value > minimum_value"),
    depth: int = Query(2, ge=1, le=3),
    limit: int = Query(50, ge=1, le=500),
    session: AsyncSession = Depends(get_session)
):
    """Retrieve elements (nodes and edges) representing politician connections."""
    service = GraphService()
    # Assuming get_graph will be updated to accept kwargs
    graph_data = await service.get_graph(
        session, 
        politician_id=politician_id, 
        party=party, state=state, category=category, minimum_value=minimum_value,
        depth=depth, limit=limit
    )
    return GraphResponse(nodes=graph_data["nodes"], edges=graph_data["edges"])
