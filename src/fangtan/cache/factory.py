"""Factory that picks the right cache backend based on settings."""
from __future__ import annotations

from fangtan.cache.base import CacheBackend, NullCache
from fangtan.cache.memory import InMemoryCache
from fangtan.settings import Settings, get_settings

_cache: CacheBackend | None = None


def get_cache(settings: Settings | None = None) -> CacheBackend:
    """Process-wide cache singleton picked from settings."""
    global _cache
    if _cache is not None:
        return _cache

    s = settings or get_settings()
    if s.cache_backend == "memory":
        _cache = InMemoryCache(max_size=s.cache_max_size, ttl=s.cache_ttl_seconds)
    elif s.cache_backend == "redis":
        from fangtan.cache.redis_backend import RedisCache

        _cache = RedisCache(s.redis_url, default_ttl=s.cache_ttl_seconds)
    else:
        _cache = NullCache()
    return _cache


def reset_cache() -> None:
    """Drop the singleton (tests only)."""
    global _cache
    _cache = None
