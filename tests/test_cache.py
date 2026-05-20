"""Cache backend tests."""
from __future__ import annotations

import pytest

from fangtan.cache import InMemoryCache, NullCache, make_key
from fangtan.cache.base import CacheBackend


@pytest.mark.asyncio
async def test_in_memory_set_get():
    cache: CacheBackend = InMemoryCache(max_size=8, ttl=60)
    await cache.set("k", "v")
    assert await cache.get("k") == "v"


@pytest.mark.asyncio
async def test_in_memory_delete():
    cache = InMemoryCache(max_size=8, ttl=60)
    await cache.set("k", "v")
    await cache.delete("k")
    assert await cache.get("k") is None


@pytest.mark.asyncio
async def test_null_cache_never_stores():
    cache = NullCache()
    await cache.set("k", "v")
    assert await cache.get("k") is None


def test_make_key_stable():
    a = make_key("ns", {"a": 1, "b": 2})
    b = make_key("ns", {"b": 2, "a": 1})
    assert a == b
    assert a.startswith("ns:")
    assert len(a) > len("ns:")


def test_make_key_namespace_separates():
    a = make_key("ns1", "payload")
    b = make_key("ns2", "payload")
    assert a != b
