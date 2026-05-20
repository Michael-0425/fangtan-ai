"""Pydantic request/response schemas for the public API."""
from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class _Base(BaseModel):
    model_config = ConfigDict(populate_by_name=True, str_strip_whitespace=True)


# ---------- analyze ----------

class AnalyzeRequest(_Base):
    city: str = Field(..., examples=["北京"])
    district: str = Field(..., examples=["朝阳"])
    community: str = Field(default="", examples=["望京 SOHO"])
    price: float = Field(..., gt=0, description="Total price in 万元 (10,000 RMB)")
    area: float = Field(..., gt=0, description="Area in ㎡")
    bedrooms: int = Field(default=2, ge=0, le=10)
    floor: Literal["低", "中", "高"] = Field(default="中")
    year_built: int | None = Field(default=None, ge=1949, le=2100)


# ---------- invest ----------

class InvestRequest(_Base):
    price: float = Field(..., gt=0, description="Purchase price in 万元")
    rent: float = Field(..., gt=0, description="Monthly rent in 元")
    down_payment_pct: float = Field(default=35.0, ge=0, le=100)
    loan_rate: float = Field(default=3.5, ge=0, le=20, description="Annual rate, %")
    loan_years: int = Field(default=30, ge=1, le=50)
    appreciation_pct: float = Field(default=3.0, ge=-20, le=30, description="Annual appreciation, %")


# ---------- mortgage ----------

class MortgageRequest(_Base):
    price: float = Field(..., gt=0)
    down_payment_pct: float = Field(default=35.0, ge=0, le=100)
    loan_rate: float = Field(default=3.5, ge=0, le=20)
    loan_years: int = Field(default=30, ge=1, le=50)
    loan_type: Literal["commercial", "fund", "combined"] = Field(default="commercial")
    fund_amount: float = Field(default=0.0, ge=0, description="Fund loan in 万元 (combined only)")


# ---------- score ----------

class ScoreRequest(_Base):
    location: float = Field(..., ge=0, le=100)
    school: float = Field(default=50.0, ge=0, le=100)
    transport: float = Field(default=50.0, ge=0, le=100)
    amenity: float = Field(default=50.0, ge=0, le=100)
    condition: float = Field(default=50.0, ge=0, le=100)
    value: float = Field(default=50.0, ge=0, le=100)


# ---------- AI advice ----------

class AdviceRequest(_Base):
    property: AnalyzeRequest
    question: str = Field(
        default="请给出综合的购房建议",
        max_length=2000,
    )
    stream: bool = Field(default=False, description="Stream response via SSE.")


class ChatMessage(_Base):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=8000)


class ChatRequest(_Base):
    property_context: AnalyzeRequest | None = None
    messages: list[ChatMessage] = Field(..., min_length=1, max_length=20)
    stream: bool = Field(default=False)


# ---------- generic ----------

class HealthResponse(_Base):
    status: Literal["ok"] = "ok"
    version: str
    llm_enabled: bool
    cache_backend: str


class ErrorBody(_Base):
    code: str
    message: str
    details: dict[str, Any] | None = None


class ErrorResponse(_Base):
    error: ErrorBody
