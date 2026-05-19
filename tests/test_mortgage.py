"""Tests for mortgage calculator."""
from fangtan.agents.mortgage_analyzer import MortgageAnalyzer


def test_commercial_loan():
    calc = MortgageAnalyzer()
    result = calc.calculate(
        total_price=500,
        down_payment_pct=0.35,
        loan_rate=0.035,
        loan_years=30,
        loan_type="commercial",
    )
    assert "月供(等额本息)" in result
    # 500万, 35% down = 325万 loan, 3.5%, 30y => ~14595/month
    assert "总利息" in result


def test_fund_loan():
    calc = MortgageAnalyzer()
    result = calc.calculate(
        total_price=200,
        down_payment_pct=0.20,
        loan_rate=0.0285,
        loan_years=30,
        loan_type="fund",
    )
    assert "月供(等额本息)" in result


def test_combined_loan():
    calc = MortgageAnalyzer()
    result = calc.calculate(
        total_price=500,
        down_payment_pct=0.35,
        loan_rate=0.035,
        loan_years=30,
        loan_type="combined",
        fund_loan_amount=80,
    )
    assert "组合贷款" in result
    assert "合计月供" in result["组合贷款"]
