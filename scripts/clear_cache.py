import asyncio
from backend.services.cache_service import CacheService
from backend.core.config import settings

async def main():
    c = CacheService(getattr(settings, "redis_url", None))
    await c.invalidate("rankings:global:l10")
    print("Cache cleared")

if __name__ == "__main__":
    asyncio.run(main())
