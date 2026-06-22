"""Backend FastAPI application entrypoint."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from backend.api.v1 import politicians as politicians_router
from backend.api.v1 import companies as companies_router
from backend.api.v1 import politicians, compare, parliamentarians, analytics
from backend.core.logger import get_logger

logger = get_logger(__name__)

app = FastAPI(title="LegisData Brasil")
app.add_middleware(GZipMiddleware, minimum_size=1000)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(politicians.router, prefix="/api/v1")
app.include_router(companies_router.router, prefix="/api/v1")
app.include_router(compare.router, prefix="/api/v1")
app.include_router(analytics.router, prefix="/api/v1")

from backend.api.v1 import expenses as expenses_router
from backend.api.v1 import attendance as attendance_router
from backend.api.v1 import votes as votes_router
from backend.api.v1 import bills as bills_router
from backend.api.v1 import rankings as rankings_router
from backend.api.v1 import compare as compare_router
from backend.api.v1 import search as search_router
from backend.api.v1 import timeline as timeline_router
from backend.api.v1 import metrics as metrics_router
from backend.api.v1 import graph as graph_router
from backend.api.v1 import alerts as alerts_router

from backend.api.v1 import analytics as analytics_router

from backend.api.v1 import deputies as deputies_router
from backend.api.v1 import senators as senators_router
from backend.api.v1 import speeches as speeches_router
from backend.api.v1 import amendments as amendments_router

app.include_router(expenses_router.router, prefix="/api/v1")
app.include_router(attendance_router.router, prefix="/api/v1")
app.include_router(votes_router.router, prefix="/api/v1")
app.include_router(bills_router.router, prefix="/api/v1")
app.include_router(rankings_router.router, prefix="/api/v1")
app.include_router(compare_router.router, prefix="/api/v1")
app.include_router(search_router.router, prefix="/api/v1")
app.include_router(timeline_router.router, prefix="/api/v1")
app.include_router(metrics_router.router, prefix="/api/v1")
app.include_router(graph_router.router, prefix="/api/v1")
app.include_router(alerts_router.router, prefix="/api/v1")
app.include_router(analytics_router.router, prefix="/api/v1")

app.include_router(deputies_router.router, prefix="/api/v1/deputies")
app.include_router(senators_router.router, prefix="/api/v1/senators")
app.include_router(speeches_router.router, prefix="/api/v1/speeches")
app.include_router(amendments_router.router, prefix="/api/v1/amendments")

from backend.api.v1 import parliamentarians as parliamentarians_router
app.include_router(parliamentarians_router.router, prefix="/api/v1/parliamentarians")


@app.get("/health")
async def health():
    """Simple health check."""
    logger.info("health_check", extra={"status": "ok"})
    return {"status": "ok"}


@app.get("/ready")
async def ready():
    """Readiness probe checking Redis availability."""
    from backend.core.health import check_redis

    redis_status = await check_redis()
    ready = redis_status.get('status') == 'ok'
    return {"ready": ready, "redis": redis_status}
