"""src/response_pool.py — 响应缓冲池（可选，预留扩展）."""

from __future__ import annotations

import asyncio
import logging
from collections import deque
from typing import Any, Callable, Coroutine, Deque

logger = logging.getLogger("tg-adapter")


class ResponsePool:
    """响应缓冲池 — 排队发送 TG 消息，避免速率限制.

    当前为简单 FIFO 队列实现。后续可扩展限速/重试逻辑。
    """

    def __init__(self, max_size: int = 256):
        self._queue: Deque[tuple[Callable[..., Coroutine], tuple, dict]] = deque()
        self._max_size = max_size
        self._task: asyncio.Task | None = None
        self._running = False

    async def start(self) -> None:
        self._running = True
        self._task = asyncio.create_task(self._worker())

    async def stop(self) -> None:
        self._running = False
        if self._task:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass

    def enqueue(self, coro: Callable[..., Coroutine], *args, **kwargs) -> None:
        if len(self._queue) >= self._max_size:
            logger.warning("ResponsePool full, dropping oldest")
            self._queue.popleft()
        self._queue.append((coro, args, kwargs))

    async def _worker(self) -> None:
        while self._running:
            try:
                if self._queue:
                    coro, args, kwargs = self._queue.popleft()
                    try:
                        await coro(*args, **kwargs)
                    except Exception:
                        logger.exception("ResponsePool task failed")
                    await asyncio.sleep(0.05)  # throttle
                else:
                    await asyncio.sleep(0.1)
            except asyncio.CancelledError:
                break
            except Exception:
                logger.exception("ResponsePool worker error")
                await asyncio.sleep(0.5)
