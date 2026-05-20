"""Application settings loaded from environment and .env file."""
from __future__ import annotations

from functools import lru_cache
from typing import Annotated, Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    """Centralised configuration for CLI, API, LLM and cache layers."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="FANGTAN_",
        case_sensitive=False,
        extra="ignore",
    )

    # --- LLM ---
    openai_api_key: str = Field(default="", description="OpenAI-compatible API key. Empty disables LLM.")
    openai_base_url: str = Field(default="https://api.openai.com/v1")
    openai_model: str = Field(default="gpt-4o-mini")
    llm_timeout_seconds: float = Field(default=60.0, ge=1.0)
    llm_max_tokens: int = Field(default=1024, ge=64)
    llm_temperature: float = Field(default=0.4, ge=0.0, le=2.0)

    # --- API ---
    api_host: str = Field(default="0.0.0.0")
    api_port: int = Field(default=8000, ge=1, le=65535)
    api_keys: Annotated[list[str], NoDecode] = Field(
        default_factory=list,
        description="Comma-separated API keys; empty = no auth.",
    )
    cors_origins: Annotated[list[str], NoDecode] = Field(default_factory=lambda: ["*"])
    rate_limit: str = Field(default="60/minute")

    # --- Cache ---
    cache_backend: Literal["memory", "redis", "none"] = Field(default="memory")
    cache_ttl_seconds: int = Field(default=86400, ge=0)
    cache_max_size: int = Field(default=1024, ge=8)
    redis_url: str = Field(default="redis://localhost:6379/0")

    # --- Logging ---
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(default="INFO")
    log_json: bool = Field(default=False, description="Render logs as JSON (production).")

    @field_validator("api_keys", "cors_origins", mode="before")
    @classmethod
    def _split_csv(cls, v: object) -> object:
        if isinstance(v, str):
            return [item.strip() for item in v.split(",") if item.strip()]
        return v

    @property
    def llm_enabled(self) -> bool:
        return bool(self.openai_api_key)

    @property
    def auth_enabled(self) -> bool:
        return bool(self.api_keys)


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return process-wide Settings singleton."""
    return Settings()


def reset_settings_cache() -> None:
    """Clear settings cache (tests only)."""
    get_settings.cache_clear()
