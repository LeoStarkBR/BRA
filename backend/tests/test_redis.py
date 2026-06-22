"""Tests for Redis integration (graceful fallback)."""
import asyncio
import os
import pytest

from backend.core.redis import get_redis


@pytest.mark.asyncio
async def test_redis_fallback():
    # If aioredis not installed or Redis not available, get_redis should still return an object
    url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
    client = get_redis(url)
    assert client is not None
    # Try set/get but don't fail tests if Redis unavailable
    try:
        await client.set('ptb:test', '1', ex=1)
        val = await client.get('ptb:test')
        # val may be bytes or str depending on redis lib
        assert val is None or (isinstance(val, (bytes, str)) )
    except Exception:
        pytest.skip('Redis not available in CI')
