"""Cache abstraction shared by in-memory and Redis backends."""
from __future__ import annotations

import hashlib
import json
from abc import ABC, abstractmethod
from typing import Any


class CacheBackend(ABC):
    """Async cache interface. Returns ``None`` on miss."""

    @abstractmethod
    async def get(self, key: str) -> str | None: ...

    @abstractmethod
    async def set(self, key: str, value: str, ttl: int | None = None) -> None: ...

    @abstractmethod
    async def delete(self, key: str) -> None: ...

    async def close(self) -> None:
        """Optional resource cleanup."""
        return None


class NullCache(CacheBackend):
    """No-op cache used when caching is disabled."""

    async def get(self, key: str) -> str | None:  # noqa: ARG002
        return None

    async def set(self, key: str, value: str, ttl: int | None = None) -> None:  # noqa: ARG002
        return None

    async def delete(self, key: str) -> None:  # noqa: ARG002
        return None


def make_key(namespace: str, payload: Any) -> str:
    """Stable SHA-256 cache key. ``payload`` is JSON-serialized."""
    blob = json.dumps(payload, ensure_ascii=False, sort_keys=True, default=str).encode("utf-8")
    digest = hashlib.sha256(blob).hexdigest()
    return f"{namespace}:{digest}"
