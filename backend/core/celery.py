"""Celery app and beat schedule configuration."""
from celery import Celery
from celery.schedules import crontab
from backend.core.config import settings

celery_app = Celery(
    "ptb",
    broker=getattr(settings, "redis_url", "redis://localhost:6379/0"),
    backend=getattr(settings, "redis_url", "redis://localhost:6379/0"),
)

# periodic tasks schedule (examples)
celery_app.conf.beat_schedule = {
    "sync-camara-daily": {
        "task": "workers.tasks.sync_camara",
        "schedule": crontab(minute=0, hour=3),
    },
    "sync-senado-daily": {
        "task": "workers.tasks.sync_senado",
        "schedule": crontab(minute=30, hour=3),
    },
    "refresh-rankings-hourly": {
        "task": "workers.tasks.refresh_rankings",
        "schedule": crontab(minute=0, hour="*/1"),
    },
    "cleanup-cache-daily": {
        "task": "workers.tasks.cleanup_cache",
        "schedule": crontab(minute=0, hour=4),
    },
}

celery_app.conf.timezone = "UTC"
