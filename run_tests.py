#!/usr/bin/env python3
"""Lightweight smoke test runner — no pytest required.

For the full test suite (API, LLM, cache) run:
    pytest
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "src"))
sys.path.insert(0, str(HERE / "tests"))

from fangtan import __version__  # noqa: E402

print(f"Version: {__version__}")

from fangtan.agents.investment_analyzer import InvestmentAnalyzer  # noqa: E402
from fangtan.agents.mortgage_analyzer import MortgageAnalyzer  # noqa: E402
from fangtan.agents.property_analyzer import PropertyAnalyzer  # noqa: E402
from fangtan.scoring.scorer import PropertyScorer  # noqa: E402

PropertyAnalyzer().analyze(city="北京", district="朝阳", price=500, area=89, bedrooms=2)
print("PropertyAnalyzer: OK")

InvestmentAnalyzer().analyze(purchase_price=500, monthly_rent=8000)
print("InvestmentAnalyzer: OK")

MortgageAnalyzer().calculate(total_price=500, fund_loan_amount=80, loan_type="combined")
print("MortgageAnalyzer: OK")

scoring_result = PropertyScorer().score(location_score=85, school_score=90, transport_score=75)
print(f"Scorer: {scoring_result['score']}/100, {scoring_result['grade']}")

from test_mortgage import test_combined_loan, test_commercial_loan, test_fund_loan  # noqa: E402

test_commercial_loan()
test_fund_loan()
test_combined_loan()
print("Mortgage tests: PASS")

from test_scoring import test_clamping, test_minimum_score, test_perfect_score  # noqa: E402

test_perfect_score()
test_minimum_score()
test_clamping()
print("Scoring tests: PASS")

print("\nALL PASS — run `pytest` for the full suite (API + LLM + cache).")
