"""Celery tasks for ETL sync and maintenance."""
from backend.core.celery import celery_app
from etl.camara.service import CamaraETLService
from backend.core.redis import get_redis
from backend.core.config import settings

redis = get_redis(getattr(settings, "redis_url", "redis://localhost:6379/0"))

@celery_app.task(name="workers.tasks.sync_camara")
def sync_camara():
    """Run Camara ETL sync using a DB session created on demand."""
    svc = CamaraETLService()
    try:
        import asyncio
        from database.connection import AsyncSessionLocal
        async def _run():
            async with AsyncSessionLocal() as session:
                return await svc.sync_deputados(session)
        res = asyncio.run(_run())
    except Exception:
        return False
    return bool(res)

@celery_app.task(name="workers.tasks.sync_senado")
def sync_senado():
    # placeholder
    return True

@celery_app.task(name="workers.tasks.sync_tse")
def sync_tse():
    return True

@celery_app.task(name="workers.tasks.sync_transparencia")
def sync_transparencia():
    return True

@celery_app.task(name="workers.tasks.refresh_rankings")
def refresh_rankings():
    """Regenerate rankings and store in redis via background script."""
    try:
        import asyncio
        from workers import tasks_refresh
        asyncio.run(tasks_refresh.refresh_rankings())
    except Exception:
        return False
    return True

@celery_app.task(name="workers.tasks.refresh_graph")
def refresh_graph():
    # placeholder for graph refresh
    return True

@celery_app.task(name="workers.tasks.cleanup_cache")
def cleanup_cache():
    try:
        if getattr(redis, "_client", None):
            import asyncio
            asyncio.run(redis._client.flushdb())
    except Exception:
        pass
    return True
