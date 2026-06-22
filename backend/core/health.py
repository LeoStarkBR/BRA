"""Health checks for integrated services."""
import asyncio
from typing import Dict

from backend.core.config import settings
from backend.core.redis import get_redis


async def check_redis() -> Dict[str, str]:
    url = getattr(settings, 'redis_url', 'redis://localhost:6379/0')
    client = get_redis(url)
    try:
        res = await client.get('ptb:health_check')
        return {'status': 'ok'}
    except Exception:
        return {'status': 'unavailable'}
