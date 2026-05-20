"""LLM integration layer (OpenAI-compatible)."""
from fangtan.llm.client import LLMClient, LLMUnavailable, get_llm_client
from fangtan.llm.prompts import (
    INVESTMENT_ADVISOR_SYSTEM,
    PROPERTY_ANALYST_SYSTEM,
    build_advice_prompt,
)

__all__ = [
    "LLMClient",
    "LLMUnavailable",
    "get_llm_client",
    "PROPERTY_ANALYST_SYSTEM",
    "INVESTMENT_ADVISOR_SYSTEM",
    "build_advice_prompt",
]
