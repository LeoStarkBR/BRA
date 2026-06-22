"""Simple scheduler helper for ETL pipelines.

This module provides a coroutine wrapper that can be invoked from Celery or an asyncio scheduler.
"""
import asyncio
import logging
from typing import Callable

logger = logging.getLogger(__name__)


async def run_with_retries(coro: Callable, retries: int = 3, delay: int = 5, *args, **kwargs):
    last_exc = None
    for attempt in range(1, retries + 1):
        try:
            return await coro(*args, **kwargs)
        except Exception as exc:
            last_exc = exc
            logger.exception('ETL task failed, attempt %s/%s', attempt, retries)
            if attempt < retries:
                await asyncio.sleep(delay)
    raise last_exc


async def schedule_daily(task_coro: Callable, hour: int = 3):
    """Schedule a daily run at the given hour (server local time)."""
    while True:
        now = asyncio.get_event_loop().time()
        # naive: sleep 24h for simplicity in this scaffold
        await asyncio.sleep(24 * 60 * 60)
        try:
            await task_coro()
        except Exception:
            logger.exception('scheduled task failed')
