"""Shared test fixtures."""
from __future__ import annotations

import os
from collections.abc import Iterator

import pytest

# Make sure tests never accidentally talk to an upstream LLM
os.environ.setdefault("FANGTAN_OPENAI_API_KEY", "")
os.environ.setdefault("FANGTAN_API_KEYS", "")
os.environ.setdefault("FANGTAN_RATE_LIMIT", "10000/minute")
os.environ.setdefault("FANGTAN_LOG_LEVEL", "WARNING")


@pytest.fixture(autouse=True)
def _reset_singletons() -> Iterator[None]:
    """Reset module-level singletons between tests so env tweaks take effect."""
    from fangtan.cache import reset_cache
    from fangtan.llm.client import reset_llm_client
    from fangtan.settings import reset_settings_cache

    reset_settings_cache()
    reset_cache()
    reset_llm_client()
    yield
    reset_settings_cache()
    reset_cache()
    reset_llm_client()


@pytest.fixture
def api_client():
    """Synchronous FastAPI test client."""
    from fastapi.testclient import TestClient

    from fangtan.api.main import create_app

    app = create_app()
    with TestClient(app) as client:
        yield client
