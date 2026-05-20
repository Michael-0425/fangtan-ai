"""LLM-powered advisory endpoints (SSE streaming + multi-turn chat)."""
from __future__ import annotations

from collections.abc import AsyncIterator

from fastapi import APIRouter, Depends, HTTPException, status
from sse_starlette.sse import EventSourceResponse

from fangtan.agents.property_analyzer import PropertyAnalyzer
from fangtan.api.auth import require_api_key
from fangtan.api.deps import cache_dep, llm_dep
from fangtan.api.schemas import AdviceRequest, AnalyzeRequest, ChatRequest
from fangtan.cache import CacheBackend, make_key
from fangtan.llm import LLMClient, LLMUnavailable, build_advice_prompt
from fangtan.logging_config import get_logger

log = get_logger("fangtan.api.ai")
router = APIRouter(prefix="/api/v1/ai", tags=["ai"], dependencies=[Depends(require_api_key)])


def _build_property_context(req: AnalyzeRequest) -> dict:
    analyzer = PropertyAnalyzer()
    return analyzer.analyze(
        city=req.city,
        district=req.district,
        community=req.community,
        price=req.price,
        area=req.area,
        bedrooms=req.bedrooms,
        floor=req.floor,
        year_built=req.year_built,
    )


def _rule_based_fallback(property_info: dict, question: str) -> str:
    """Lightweight non-LLM advice used when the LLM is unavailable."""
    suggestion = property_info.get("AI建议", "")
    note = property_info.get("注意", "")
    return (
        "【规则引擎建议 · 未启用 LLM】\n"
        f"针对您的提问：{question}\n\n"
        f"{suggestion}\n\n"
        "补充提示：\n"
        "• 关注 LPR 利率最近 6 个月走势，影响月供\n"
        "• 一线城市优先关注地段+学区，三四线优先关注流动性\n"
        "• 投资标的优先看「租售比」与「人口净流入」\n\n"
        f"{note}"
    )


@router.post("/advice")
async def advice(
    req: AdviceRequest,
    llm: LLMClient = Depends(llm_dep),
    cache: CacheBackend = Depends(cache_dep),
):
    """One-shot AI advice. Supports streaming via ``stream=true`` (SSE)."""
    property_info = _build_property_context(req.property)
    prompt = build_advice_prompt(property_info, user_question=req.question)
    cache_key = make_key("advice", {"model": llm.settings.openai_model, "prompt": prompt})

    if req.stream:
        if not llm.enabled:
            fallback_text = _rule_based_fallback(property_info, req.question)
            return EventSourceResponse(_text_to_sse(fallback_text), media_type="text/event-stream")
        return EventSourceResponse(
            _llm_stream(llm, prompt, cache, cache_key),
            media_type="text/event-stream",
        )

    cached = await cache.get(cache_key)
    if cached:
        return {"advice": cached, "source": "cache", "property": property_info}

    if not llm.enabled:
        return {
            "advice": _rule_based_fallback(property_info, req.question),
            "source": "fallback",
            "property": property_info,
        }

    try:
        answer = llm.complete(prompt)
    except LLMUnavailable as exc:
        log.warning("llm_unavailable_falling_back", error=str(exc))
        return {
            "advice": _rule_based_fallback(property_info, req.question),
            "source": "fallback",
            "property": property_info,
        }

    await cache.set(cache_key, answer)
    return {"advice": answer, "source": "llm", "property": property_info}


@router.post("/chat")
async def chat(
    req: ChatRequest,
    llm: LLMClient = Depends(llm_dep),
):
    """Stateless multi-turn chat. Caller maintains conversation history."""
    if req.messages[-1].role != "user":
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The last message must be from 'user'.",
        )

    history = [m.model_dump() for m in req.messages[:-1]]
    last_user = req.messages[-1].content

    if req.property_context is not None:
        property_info = _build_property_context(req.property_context)
        user_prompt = build_advice_prompt(property_info, user_question=last_user)
    else:
        user_prompt = last_user

    if not llm.enabled:
        text = (
            "【未启用 LLM】请在 .env 中设置 FANGTAN_OPENAI_API_KEY 后再使用对话功能。"
            f"\n\n你刚才问的是：{last_user}"
        )
        if req.stream:
            return EventSourceResponse(_text_to_sse(text), media_type="text/event-stream")
        return {"reply": text, "source": "fallback"}

    if req.stream:
        return EventSourceResponse(
            _llm_stream_messages(llm, user_prompt, history),
            media_type="text/event-stream",
        )

    try:
        reply = llm.complete(user_prompt, history=history)
    except LLMUnavailable as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"LLM upstream error: {exc}",
        ) from exc
    return {"reply": reply, "source": "llm"}


async def _llm_stream(
    llm: LLMClient,
    prompt: str,
    cache: CacheBackend,
    cache_key: str,
) -> AsyncIterator[dict]:
    chunks: list[str] = []
    try:
        async for delta in llm.astream(prompt):
            chunks.append(delta)
            yield {"event": "delta", "data": delta}
    except LLMUnavailable as exc:
        yield {"event": "error", "data": str(exc)}
        return
    full = "".join(chunks)
    if full:
        await cache.set(cache_key, full)
    yield {"event": "done", "data": "[DONE]"}


async def _llm_stream_messages(
    llm: LLMClient,
    prompt: str,
    history: list[dict],
) -> AsyncIterator[dict]:
    try:
        async for delta in llm.astream(prompt, history=history):
            yield {"event": "delta", "data": delta}
    except LLMUnavailable as exc:
        yield {"event": "error", "data": str(exc)}
        return
    yield {"event": "done", "data": "[DONE]"}


async def _text_to_sse(text: str) -> AsyncIterator[dict]:
    """Emit a static text as a single delta + done. Used for fallback paths."""
    yield {"event": "delta", "data": text}
    yield {"event": "done", "data": "[DONE]"}
