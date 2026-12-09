"""
In-Memory Async TTL Cache Utility — Phase 11 Performance & Optimization.

Provides thread-safe async caching for high-frequency read operations
(e.g., dashboard overview statistics, metadata queries, and public category lists).
"""

import asyncio
import time
from typing import Any, TypeVar

T = TypeVar("T")


class InMemoryTTLCache:
    """Lightweight in-memory cache with configurable TTL expiration."""

    def __init__(self, default_ttl_seconds: float = 10.0) -> None:
        self._cache: dict[str, tuple[Any, float]] = {}
        self._default_ttl = default_ttl_seconds
        self._lock = asyncio.Lock()

    async def get(self, key: str) -> Any | None:
        """Retrieve value if unexpired, else return None."""
        async with self._lock:
            if key not in self._cache:
                return None
            val, expires_at = self._cache[key]
            if time.monotonic() > expires_at:
                del self._cache[key]
                return None
            return val

    async def set(self, key: str, value: Any, ttl_seconds: float | None = None) -> None:
        """Store value with TTL."""
        ttl = ttl_seconds if ttl_seconds is not None else self._default_ttl
        async with self._lock:
            self._cache[key] = (value, time.monotonic() + ttl)

    async def clear(self, prefix: str | None = None) -> None:
        """Clear all keys or keys matching prefix."""
        async with self._lock:
            if prefix is None:
                self._cache.clear()
            else:
                keys_to_del = [k for k in self._cache if k.startswith(prefix)]
                for k in keys_to_del:
                    del self._cache[k]


cache = InMemoryTTLCache(default_ttl_seconds=10.0)
