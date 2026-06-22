"""API routes for system alerts and anomaly detection."""
from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from database.connection import get_session
from backend.services.alerts_service import AlertsService
from backend.schemas.alert import AlertList, AlertRead

router = APIRouter()


@router.get("/alerts", response_model=AlertList)
async def list_alerts(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    politician_id: Optional[int] = Query(None),
    session: AsyncSession = Depends(get_session)
):
    """Retrieve system alerts with pagination and optional politician filter."""
    service = AlertsService(session)
    items, total = await service.list_alerts(page=page, size=size, politician_id=politician_id)
    return AlertList(
        items=[AlertRead.model_validate(i) for i in items],
        total=total,
        page=page,
        size=size
    )


@router.post("/alerts/trigger", status_code=200)
async def trigger_alerts(session: AsyncSession = Depends(get_session)):
    """Manually trigger the anomaly detection engine to scan database and create alerts."""
    service = AlertsService(session)
    created = await service.generate_alerts()
    return {"status": "success", "created": created}
