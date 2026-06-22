"""Cache helpers for rankings and profiles using Redis."""
import json
from typing import Any, Optional
from backend.core.redis import get_redis
from backend.core.config import settings


class CacheService:
    def __init__(self, redis_url: Optional[str] = None):
        self.redis = get_redis(redis_url or getattr(settings, 'redis_url', 'redis://localhost:6379/0'))

    async def get(self, key: str) -> Optional[Any]:
        try:
            val = await self.redis.get(key)
        except Exception:
            return None
        if val is None:
            return None
        try:
            if isinstance(val, bytes):
                val = val.decode()
            return json.loads(val)
        except Exception:
            return val

    async def set(self, key: str, value: Any, ttl: int = 3600) -> None:
        try:
            payload = json.dumps(value)
            await self.redis.set(key, payload, ex=ttl)
        except Exception:
            pass

    async def invalidate(self, key: str) -> None:
        try:
            await self.redis._client.delete(key)
        except Exception:
            pass
