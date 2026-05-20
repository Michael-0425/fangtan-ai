"""LLM client tests (no network — verifies fallback behavior)."""
from __future__ import annotations

import pytest

from fangtan.llm import LLMClient, LLMUnavailable, build_advice_prompt
from fangtan.settings import Settings


def _settings(api_key: str = "") -> Settings:
    return Settings(openai_api_key=api_key)


def test_disabled_when_no_key():
    client = LLMClient(settings=_settings(""))
    assert client.enabled is False
    with pytest.raises(LLMUnavailable):
        client.complete("hi")


def test_enabled_with_key():
    """When key is set we should not raise immediately — only on actual upstream call."""
    client = LLMClient(settings=_settings("sk-test"))
    assert client.enabled is True
    # Constructing the underlying SDK should work without making any HTTP call
    assert client.sync is not None


def test_build_advice_prompt_embeds_context():
    info = {"城市": "北京", "总价": "500万"}
    prompt = build_advice_prompt(info, user_question="值得买吗？")
    assert "北京" in prompt
    assert "500万" in prompt
    assert "值得买吗？" in prompt


def test_build_messages_includes_history():
    client = LLMClient(settings=_settings("sk-test"))
    msgs = client._build_messages(
        "system",
        [{"role": "user", "content": "old"}, {"role": "assistant", "content": "reply"}],
        "new",
    )
    assert msgs[0] == {"role": "system", "content": "system"}
    assert msgs[1]["content"] == "old"
    assert msgs[2]["content"] == "reply"
    assert msgs[-1] == {"role": "user", "content": "new"}


def test_build_messages_filters_bad_roles():
    client = LLMClient(settings=_settings("sk-test"))
    msgs = client._build_messages(
        "sys",
        [{"role": "system", "content": "should be dropped"}, {"role": "user", "content": ""}],
        "q",
    )
    # Only system + final user remain (drops system-in-history and empty content)
    assert len(msgs) == 2
    assert msgs[0]["role"] == "system"
    assert msgs[1] == {"role": "user", "content": "q"}
