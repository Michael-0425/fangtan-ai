"""Settings tests."""
from __future__ import annotations

from fangtan.settings import Settings


def test_defaults():
    s = Settings()
    assert s.openai_base_url.startswith("https://")
    assert s.cache_backend == "memory"
    assert s.llm_enabled is False
    assert s.auth_enabled is False


def test_csv_split_for_api_keys():
    s = Settings(api_keys="a, b , c")
    assert s.api_keys == ["a", "b", "c"]


def test_csv_split_for_cors_origins():
    s = Settings(cors_origins="https://a.com, https://b.com")
    assert s.cors_origins == ["https://a.com", "https://b.com"]


def test_auth_enabled_flag():
    assert Settings(api_keys=["secret"]).auth_enabled is True
    assert Settings(api_keys=[]).auth_enabled is False


def test_llm_enabled_flag():
    assert Settings(openai_api_key="sk-1").llm_enabled is True
    assert Settings(openai_api_key="").llm_enabled is False
