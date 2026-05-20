"""FastAPI dependency providers (settings / cache / llm)."""
from __future__ import annotations

from fastapi import Depends

from fangtan.cache import CacheBackend, get_cache
from fangtan.llm import LLMClient, get_llm_client
from fangtan.settings import Settings, get_settings


def settings_dep() -> Settings:
    return get_settings()


def cache_dep(settings: Settings = Depends(settings_dep)) -> CacheBackend:
    return get_cache(settings)


def llm_dep() -> LLMClient:
    return get_llm_client()
