#!/usr/bin/env python3
"""Run all tests and verification."""
import sys, json
sys.path.insert(0, '/tmp/fangtan-ai/src')
sys.path.insert(0, '/tmp/fangtan-ai/tests')

from fangtan import __version__
print(f'Version: {__version__}')

from fangtan.agents.property_analyzer import PropertyAnalyzer
from fangtan.agents.investment_analyzer import InvestmentAnalyzer
from fangtan.agents.mortgage_analyzer import MortgageAnalyzer
from fangtan.scoring.scorer import PropertyScorer

a = PropertyAnalyzer()
r = a.analyze(city='北京', district='朝阳', price=500, area=89, bedrooms=2)
print(f'PropertyAnalyzer: OK')

i = InvestmentAnalyzer()
ir = i.analyze(purchase_price=500, monthly_rent=8000)
print(f'InvestmentAnalyzer: OK')

m = MortgageAnalyzer()
mr = m.calculate(total_price=500, fund_loan_amount=80, loan_type='combined')
print(f'MortgageAnalyzer: OK')

s = PropertyScorer()
sr = s.score(location_score=85, school_score=90, transport_score=75)
print(f'Scorer: {sr["score"]}/100, {sr["grade"]}')

from test_mortgage import test_commercial_loan, test_fund_loan, test_combined_loan
test_commercial_loan()
test_fund_loan()
test_combined_loan()
print('Mortgage tests: PASS')

from test_scoring import test_perfect_score, test_minimum_score, test_clamping
test_perfect_score()
test_minimum_score()
test_clamping()
print('Scoring tests: PASS')

print('\nALL PASS')
