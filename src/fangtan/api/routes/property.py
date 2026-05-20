"""Property analysis endpoints — thin wrappers over the existing agents."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from fangtan.agents.investment_analyzer import InvestmentAnalyzer
from fangtan.agents.mortgage_analyzer import MortgageAnalyzer
from fangtan.agents.property_analyzer import PropertyAnalyzer
from fangtan.api.auth import require_api_key
from fangtan.api.schemas import (
    AnalyzeRequest,
    InvestRequest,
    MortgageRequest,
    ScoreRequest,
)
from fangtan.scoring.scorer import PropertyScorer

router = APIRouter(prefix="/api/v1", tags=["property"], dependencies=[Depends(require_api_key)])


@router.post("/analyze")
async def analyze(req: AnalyzeRequest) -> dict:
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


@router.post("/invest")
async def invest(req: InvestRequest) -> dict:
    analyzer = InvestmentAnalyzer()
    return analyzer.analyze(
        purchase_price=req.price,
        monthly_rent=req.rent,
        down_payment_pct=req.down_payment_pct / 100,
        loan_rate=req.loan_rate / 100,
        loan_years=req.loan_years,
        annual_appreciation=req.appreciation_pct / 100,
    )


@router.post("/mortgage")
async def mortgage(req: MortgageRequest) -> dict:
    analyzer = MortgageAnalyzer()
    return analyzer.calculate(
        total_price=req.price,
        down_payment_pct=req.down_payment_pct / 100,
        loan_rate=req.loan_rate / 100,
        loan_years=req.loan_years,
        loan_type=req.loan_type,
        fund_loan_amount=req.fund_amount,
    )


@router.post("/score")
async def score(req: ScoreRequest) -> dict:
    scorer = PropertyScorer()
    return scorer.score(
        location_score=req.location,
        school_score=req.school,
        transport_score=req.transport,
        amenity_score=req.amenity,
        condition_score=req.condition,
        value_score=req.value,
    )
