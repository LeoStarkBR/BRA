"""Redis helper (async) with graceful fallback if redis not available."""
import asyncio
from typing import Optional

try:
    import aioredis
except Exception:  # pragma: no cover - optional dependency
    aioredis = None


class RedisClient:
    def __init__(self, url: str):
        self.url = url
        self._client: Optional["aioredis.Redis"] = None

    async def _ensure(self):
        if not aioredis:
            raise RuntimeError("aioredis not installed")
        if self._client is None:
            self._client = await aioredis.from_url(self.url, encoding='utf-8', decode_responses=False)

    async def get(self, key: str):
        try:
            await self._ensure()
        except RuntimeError:
            return None
        return await self._client.get(key)

    async def set(self, key: str, value: str, ex: Optional[int] = None):
        try:
            await self._ensure()
        except RuntimeError:
            return None
        return await self._client.set(key, value, ex=ex)

    async def close(self):
        if self._client:
            try:
                await self._client.close()
            except Exception:
                pass


# module-level client instance created lazily
_redis_client: Optional[RedisClient] = None


def get_redis(url: str) -> RedisClient:
    global _redis_client
    if _redis_client is None:
        _redis_client = RedisClient(url)
    return _redis_client
