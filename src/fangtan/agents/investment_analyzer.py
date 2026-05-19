"""Investment analysis agent for Chinese real estate.

Calculates ROI, cash flow, cap rate, and provides investment recommendations
based on Chinese market conditions.
"""


class InvestmentAnalyzer:
    """Analyze investment potential of a property."""

    def analyze(
        self,
        purchase_price: float,    # 万元
        monthly_rent: float,       # 元/月
        down_payment_pct: float = 0.35,
        loan_rate: float = 0.035,
        loan_years: int = 30,
        annual_appreciation: float = 0.03,
        rental_growth: float = 0.02,
        holding_years: int = 5,
    ) -> dict:
        """Full investment analysis."""
        price = purchase_price * 10000  # Convert to 元
        down_payment = price * down_payment_pct
        loan_amount = price - down_payment

        # Monthly payment (等额本息)
        monthly_rate = loan_rate / 12
        months = loan_years * 12
        if monthly_rate > 0:
            monthly_payment = loan_amount * monthly_rate * (1 + monthly_rate)**months / ((1 + monthly_rate)**months - 1)
        else:
            monthly_payment = loan_amount / months

        # Annual metrics
        annual_rent = monthly_rent * 12
        annual_payment = monthly_payment * 12
        annual_cash_flow = annual_rent - annual_payment

        # ROI metrics
        gross_yield = annual_rent / price * 100
        net_yield = (annual_rent - annual_payment) / down_payment * 100 if down_payment > 0 else 0

        # Holding period projection
        total_rent = 0
        total_payments = 0
        for y in range(holding_years):
            rent_y = annual_rent * (1 + rental_growth) ** y
            payment_y = annual_payment
            total_rent += rent_y
            total_payments += payment_y

        # Appreciation
        future_value = price * (1 + annual_appreciation) ** holding_years
        appreciation = future_value - price

        # Total return
        total_return = appreciation + (total_rent - total_payments)
        total_roi = total_return / down_payment * 100 if down_payment > 0 else 0
        annualized_roi = ((1 + total_return / price) ** (1/holding_years) - 1) * 100

        cap_rate = (annual_rent - annual_payment) / price * 100

        return {
            "投资概览": {
                "购入价格": f"{purchase_price}万元",
                "首付": f"{down_payment/10000:.1f}万元 ({down_payment_pct*100:.0f}%)",
                "贷款金额": f"{loan_amount/10000:.1f}万元",
                "月供": f"{monthly_payment:.0f}元",
                "年供": f"{annual_payment/10000:.2f}万元",
            },
            "收益指标": {
                "年租金收入": f"{annual_rent/10000:.2f}万元",
                "毛收益率": f"{gross_yield:.2f}%",
                "净现金流": f"{annual_cash_flow/10000:.2f}万元/年",
                "净收益率(杠杆)": f"{net_yield:.2f}%",
                "资本化率": f"{cap_rate:.2f}%",
            },
            f"{holding_years}年持有期": {
                "总租金收入": f"{total_rent/10000:.1f}万元",
                "总还款": f"{total_payments/10000:.1f}万元",
                "房产升值": f"{appreciation/10000:.1f}万元 (年化{annual_appreciation*100:.1f}%)",
                "未来估值": f"{future_value/10000:.1f}万元",
                "总回报": f"{total_return/10000:.1f}万元",
                "总ROI": f"{total_roi:.1f}%",
                "年化ROI": f"{annualized_roi:.1f}%",
            },
            "投资建议": self._recommendation(gross_yield, net_yield, annualized_roi, cap_rate, holding_years),
        }

    @staticmethod
    def _recommendation(gross: float, net: float, annualized: float, cap: float, years: int) -> str:
        """Generate investment recommendation."""
        if gross >= 4 and net >= 8:
            return "🔥 优秀投资标的！租售比健康，杠杆回报率高。"
        elif gross >= 3 and net >= 5:
            return "✅ 良好的投资选择，现金流为正，建议持有。"
        elif gross >= 2:
            return "⚠️ 租金回报一般，主要收益依赖升值。需关注市场趋势。"
        else:
            return "❌ 租售比偏低，如非自住建议谨慎。中国一二线城市普遍存在此问题。"
