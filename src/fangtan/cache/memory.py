"""In-process TTL cache backend (default)."""
from __future__ import annotations

from cachetools import TTLCache

from fangtan.cache.base import CacheBackend


class InMemoryCache(CacheBackend):
    """Process-local LRU + TTL cache. Safe for single-worker uvicorn."""

    def __init__(self, *, max_size: int = 1024, ttl: int = 86400) -> None:
        self._default_ttl = ttl
        self._store: TTLCache[str, str] = TTLCache(maxsize=max_size, ttl=ttl)

    async def get(self, key: str) -> str | None:
        return self._store.get(key)

    async def set(self, key: str, value: str, ttl: int | None = None) -> None:
        # cachetools applies a single TTL per cache instance; for per-item TTL we'd need
        # multiple buckets. Default TTL is enough for this app.
        del ttl
        self._store[key] = value

    async def delete(self, key: str) -> None:
        self._store.pop(key, None)
