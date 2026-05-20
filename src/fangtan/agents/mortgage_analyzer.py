"""Chinese mortgage calculator.

Supports:
  - 商业贷款 (Commercial loan)
  - 公积金贷款 (Provident fund loan)
  - 组合贷款 (Combined loan)
  - 等额本息 (Equal monthly payment)
  - 等额本金 (Equal principal payment)
"""
from fangtan.config import DEFAULT_FUND_LIMIT, FUND_LOAN_LIMITS, FUND_RATE_5Y, LPR_5Y


class MortgageAnalyzer:
    """Calculate Chinese mortgage payments."""

    def calculate(
        self,
        total_price: float,       # 万元
        down_payment_pct: float = 0.35,
        loan_rate: float = None,
        loan_years: int = 30,
        loan_type: str = "commercial",
        fund_loan_amount: float = 0,  # 万元
    ) -> dict:
        """Calculate mortgage details."""
        price = total_price * 10000
        down_payment = price * down_payment_pct

        if loan_type == "fund":
            rate = loan_rate if loan_rate else FUND_RATE_5Y
            loan = price - down_payment
            return self._calc_single(loan, rate, loan_years, "公积金")

        elif loan_type == "combined":
            rate_comm = loan_rate if loan_rate else LPR_5Y
            rate_fund = FUND_RATE_5Y
            fund_limit = FUND_LOAN_LIMITS.get("北京", DEFAULT_FUND_LIMIT)
            fund_amount = min(fund_loan_amount, fund_limit) * 10000 if fund_loan_amount > 0 else min(price - down_payment, fund_limit * 10000)
            comm_amount = price - down_payment - fund_amount

            if comm_amount <= 0:
                return self._calc_single(fund_amount, rate_fund, loan_years, "公积金")

            r1 = self._calc_single(comm_amount, rate_comm, loan_years, "商业")
            r2 = self._calc_single(fund_amount, rate_fund, loan_years, "公积金")

            return {
                "组合贷款": {
                    "商业部分": r1["月供(等额本息)"],
                    "公积金部分": r2["月供(等额本息)"],
                    "合计月供": f"{r1['月供(等额本息)金额'] + r2['月供(等额本息)金额']:.0f}元",
                },
                "贷款明细": {
                    "商业贷款": f"{comm_amount/10000:.1f}万元 (利率{rate_comm*100:.2f}%)",
                    "公积金贷款": f"{fund_amount/10000:.1f}万元 (利率{rate_fund*100:.2f}%)",
                    "总贷款": f"{(comm_amount + fund_amount)/10000:.1f}万元",
                    "总利息": f"{(r1['总利息'] + r2['总利息'])/10000:.1f}万元",
                },
            }

        else:  # commercial
            rate = loan_rate if loan_rate else LPR_5Y
            loan = price - down_payment
            return self._calc_single(loan, rate, loan_years, "商业")

    def _calc_single(self, loan: float, rate: float, years: int, label: str) -> dict:
        """Calculate single loan type."""
        monthly_rate = rate / 12
        months = years * 12

        # 等额本息
        if monthly_rate > 0:
            monthly_benxi = loan * monthly_rate * (1 + monthly_rate)**months / ((1 + monthly_rate)**months - 1)
        else:
            monthly_benxi = loan / months
        total_benxi = monthly_benxi * months
        interest_benxi = total_benxi - loan

        # 等额本金
        monthly_principal = loan / months
        first_month = monthly_principal + loan * monthly_rate
        last_month = monthly_principal + monthly_principal * monthly_rate
        total_benjin = (first_month + last_month) / 2 * months
        interest_benjin = total_benjin - loan

        return {
            f"{label}贷款": {
                "贷款金额": f"{loan/10000:.1f}万元",
                "利率": f"{rate*100:.2f}%",
                "期限": f"{years}年",
            },
            "月供(等额本息)": f"{monthly_benxi:.0f}元",
            "月供(等额本息)金额": monthly_benxi,
            "月供(等额本金)首月": f"{first_month:.0f}元",
            "月供(等额本金)末月": f"{last_month:.0f}元",
            "总利息(等额本息)": f"{interest_benxi/10000:.1f}万元",
            "总利息(等额本金)": f"{interest_benjin/10000:.1f}万元",
            "总利息": interest_benxi,
            "节省利息": f"{(interest_benxi - interest_benjin)/10000:.1f}万元 (等额本金更少)",
        }
