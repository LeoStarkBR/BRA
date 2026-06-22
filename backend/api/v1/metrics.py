"""Prometheus metrics endpoint.
Provides /api/v1/metrics if prometheus_client is installed; otherwise returns a helpful message.
"""
from fastapi import APIRouter, Response

router = APIRouter()

try:
    from prometheus_client import generate_latest, CONTENT_TYPE_LATEST, CollectorRegistry
    from prometheus_client import Counter, Histogram
    from prometheus_client import REGISTRY
    PROM_AVAILABLE = True
except Exception:
    PROM_AVAILABLE = False

if PROM_AVAILABLE:
    # Example metrics - extend as needed
    REQUEST_COUNT = Counter("ptb_requests_total", "Total HTTP requests (sample)", ["method", "endpoint"])
    REQUEST_LATENCY = Histogram("ptb_request_latency_seconds", "Request latency seconds (sample)")


@router.get("/metrics")
async def metrics():
    """Expose Prometheus metrics or an informative message if the client is missing."""
    if not PROM_AVAILABLE:
        return {"error": "prometheus_client not installed. Install prometheus_client to enable metrics."}
    # Return current registry metrics
    data = generate_latest(REGISTRY)
    return Response(content=data, media_type=CONTENT_TYPE_LATEST)
