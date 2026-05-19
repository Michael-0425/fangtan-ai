"""Example: Property analysis for Beijing apartment."""
from fangtan.agents.property_analyzer import PropertyAnalyzer
from fangtan.agents.investment_analyzer import InvestmentAnalyzer
from fangtan.scoring.scorer import PropertyScorer
from fangtan.agents.mortgage_analyzer import MortgageAnalyzer

import json

def main():
    print("=" * 60)
    print("🏠 FangTan AI 示例 — 北京朝阳区房产分析")
    print("=" * 60)

    # 1. Property analysis
    print("\n📊 Step 1: 房产分析")
    print("-" * 40)
    analyzer = PropertyAnalyzer()
    result = analyzer.analyze(
        city="北京",
        district="朝阳",
        community="望京新城",
        price=500,      # 500万
        area=89,        # 89㎡
        bedrooms=2,
        floor="中",
        year_built=2015,
    )
    for k, v in result.items():
        print(f"  {k}: {v}")

    # 2. Investment analysis
    print("\n💰 Step 2: 投资回报分析")
    print("-" * 40)
    investor = InvestmentAnalyzer()
    invest_result = investor.analyze(
        purchase_price=500,
        monthly_rent=8000,
        down_payment_pct=0.35,
        loan_rate=0.035,
        loan_years=30,
        annual_appreciation=0.03,
    )
    for k, v in invest_result.items():
        print(f"  {k}: {v}")

    # 3. Mortgage calculation
    print("\n🏦 Step 3: 房贷计算")
    print("-" * 40)
    mortgage = MortgageAnalyzer()
    mortgage_result = mortgage.calculate(
        total_price=500,
        down_payment_pct=0.35,
        loan_rate=0.035,
        loan_years=30,
        loan_type="combined",
        fund_loan_amount=80,
    )
    for k, v in mortgage_result.items():
        print(f"  {k}: {v}")

    # 4. Property scoring
    print("\n⭐ Step 4: 房产评分")
    print("-" * 40)
    scorer = PropertyScorer()
    score_result = scorer.score(
        location_score=85,
        school_score=75,
        transport_score=90,
        amenity_score=80,
        condition_score=70,
        value_score=65,
    )
    print(f"  综合得分: {score_result['score']}/100")
    print(f"  等级: {score_result['grade']}")
    print(f"  建议: {score_result['recommendation']}")
    print(f"  分项: {json.dumps(score_result['breakdown']['分项得分'], ensure_ascii=False, indent=4)}")

    print("\n" + "=" * 60)
    print("✅ 示例完成！")

if __name__ == "__main__":
    main()
