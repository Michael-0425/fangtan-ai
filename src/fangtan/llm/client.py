"""OpenAI-compatible LLM client with streaming and graceful fallback."""
from __future__ import annotations

from collections.abc import AsyncIterator, Iterator
from typing import Any

from openai import APIError, AsyncOpenAI, OpenAI

from fangtan.llm.prompts import PROPERTY_ANALYST_SYSTEM
from fangtan.logging_config import get_logger
from fangtan.settings import Settings, get_settings

log = get_logger(__name__)


class LLMUnavailable(RuntimeError):
    """Raised when LLM is not configured or the upstream call fails."""


class LLMClient:
    """Thin wrapper over openai SDK that works with any OpenAI-compatible endpoint.

    When ``api_key`` is empty, every call raises ``LLMUnavailable`` and callers
    should fall back to the rule-based engine. This keeps the CLI/API usable
    without network access and lets CI run without secrets.
    """

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()
        self._sync: OpenAI | None = None
        self._async: AsyncOpenAI | None = None

    @property
    def enabled(self) -> bool:
        return self.settings.llm_enabled

    def _client_kwargs(self) -> dict[str, Any]:
        return {
            "api_key": self.settings.openai_api_key,
            "base_url": self.settings.openai_base_url,
            "timeout": self.settings.llm_timeout_seconds,
        }

    @property
    def sync(self) -> OpenAI:
        if not self.enabled:
            raise LLMUnavailable("FANGTAN_OPENAI_API_KEY is not set")
        if self._sync is None:
            self._sync = OpenAI(**self._client_kwargs())
        return self._sync

    @property
    def aio(self) -> AsyncOpenAI:
        if not self.enabled:
            raise LLMUnavailable("FANGTAN_OPENAI_API_KEY is not set")
        if self._async is None:
            self._async = AsyncOpenAI(**self._client_kwargs())
        return self._async

    def complete(
        self,
        user_prompt: str,
        *,
        system_prompt: str = PROPERTY_ANALYST_SYSTEM,
        history: list[dict[str, str]] | None = None,
    ) -> str:
        """Single-shot completion. Returns full assistant message."""
        messages = self._build_messages(system_prompt, history, user_prompt)
        try:
            resp = self.sync.chat.completions.create(
                model=self.settings.openai_model,
                messages=messages,
                temperature=self.settings.llm_temperature,
                max_tokens=self.settings.llm_max_tokens,
            )
        except APIError as exc:  # network / auth / quota errors
            log.warning("llm_call_failed", error=str(exc), model=self.settings.openai_model)
            raise LLMUnavailable(str(exc)) from exc
        return (resp.choices[0].message.content or "").strip()

    def stream(
        self,
        user_prompt: str,
        *,
        system_prompt: str = PROPERTY_ANALYST_SYSTEM,
        history: list[dict[str, str]] | None = None,
    ) -> Iterator[str]:
        """Synchronous streaming. Yields content deltas."""
        messages = self._build_messages(system_prompt, history, user_prompt)
        try:
            stream = self.sync.chat.completions.create(
                model=self.settings.openai_model,
                messages=messages,
                temperature=self.settings.llm_temperature,
                max_tokens=self.settings.llm_max_tokens,
                stream=True,
            )
        except APIError as exc:
            raise LLMUnavailable(str(exc)) from exc
        for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta

    async def astream(
        self,
        user_prompt: str,
        *,
        system_prompt: str = PROPERTY_ANALYST_SYSTEM,
        history: list[dict[str, str]] | None = None,
    ) -> AsyncIterator[str]:
        """Async streaming for FastAPI SSE responses."""
        messages = self._build_messages(system_prompt, history, user_prompt)
        try:
            stream = await self.aio.chat.completions.create(
                model=self.settings.openai_model,
                messages=messages,
                temperature=self.settings.llm_temperature,
                max_tokens=self.settings.llm_max_tokens,
                stream=True,
            )
        except APIError as exc:
            raise LLMUnavailable(str(exc)) from exc
        async for chunk in stream:
            if not chunk.choices:
                continue
            delta = chunk.choices[0].delta.content
            if delta:
                yield delta

    @staticmethod
    def _build_messages(
        system_prompt: str,
        history: list[dict[str, str]] | None,
        user_prompt: str,
    ) -> list[dict[str, str]]:
        messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
        if history:
            for msg in history:
                role = msg.get("role")
                content = msg.get("content")
                if role in {"user", "assistant"} and content:
                    messages.append({"role": role, "content": content})
        messages.append({"role": "user", "content": user_prompt})
        return messages


_default_client: LLMClient | None = None


def get_llm_client() -> LLMClient:
    """Process-wide singleton, lazy-constructed."""
    global _default_client
    if _default_client is None:
        _default_client = LLMClient()
    return _default_client


def reset_llm_client() -> None:
    """Reset singleton (tests only)."""
    global _default_client
    _default_client = None
