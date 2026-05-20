"""Redis-backed cache (optional, requires ``[redis]`` extra)."""
from __future__ import annotations

from fangtan.cache.base import CacheBackend


class RedisCache(CacheBackend):
    """Async Redis cache. Lazy-imports the redis client so the core package
    stays installable without the optional dependency."""

    def __init__(self, url: str, *, default_ttl: int = 86400) -> None:
        try:
            from redis.asyncio import Redis  # type: ignore[import-untyped]
        except ImportError as exc:  # pragma: no cover
            raise RuntimeError(
                "Redis backend requires the 'redis' package. Install with `pip install fangtan-ai[redis]`."
            ) from exc

        self._client = Redis.from_url(url, encoding="utf-8", decode_responses=True)
        self._default_ttl = default_ttl

    async def get(self, key: str) -> str | None:
        return await self._client.get(key)

    async def set(self, key: str, value: str, ttl: int | None = None) -> None:
        await self._client.set(key, value, ex=ttl or self._default_ttl)

    async def delete(self, key: str) -> None:
        await self._client.delete(key)

    async def close(self) -> None:
        await self._client.aclose()
