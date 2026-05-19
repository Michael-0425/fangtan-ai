"""Property analysis agent with AI-powered insights."""
from fangtan.config import get_city_tier
from fangtan.data.models import Property


class PropertyAnalyzer:
    """Analyze a property and provide AI-powered insights."""

    def analyze(
        self,
        city: str,
        district: str,
        community: str = "",
        price: float = 0,
        area: float = 0,
        bedrooms: int = 2,
        floor: str = "中",
        year_built: int = None,
    ) -> dict:
        """Analyze a property based on basic parameters."""
        prop = Property(
            city=city, district=district, community=community,
            price=price, area=area, bedrooms=bedrooms,
            floor_level=floor, year_built=year_built,
        )

        tier = get_city_tier(city)
        unit_price = prop.price_per_sqm
        context = self._market_context(city, tier, unit_price)

        per_room_price = round(price / bedrooms, 1) if bedrooms > 0 else 0

        return {
            "房产基本信息": {
                "城市": f"{city}（{tier}）",
                "区域": district,
                "小区": community or "未指定",
                "总价": f"{price}万元",
                "面积": f"{area}㎡",
                "户型": f"{bedrooms}居室",
                "楼层": floor,
                "建造年份": year_built or "未知",
            },
            "价格分析": {
                "单价": f"{unit_price:.0f}元/㎡",
                "每居室均价": f"{per_room_price}万元",
                "城市能级": tier,
                **context,
            },
            "AI建议": self._ai_suggestion(city, tier, unit_price, year_built),
            "注意": "以上分析基于市场基准数据，实际价值需结合实地看房和最新成交数据。",
        }

    def _market_context(self, city: str, tier: str, unit_price: float) -> dict:
        """Provide market context based on city tier and price."""
        context = {}
        avg_prices = {
            "一线": {"low": 40000, "high": 100000, "note": "一线城市均价4-10万/㎡"},
            "新一线": {"low": 15000, "high": 40000, "note": "新一线城市均价1.5-4万/㎡"},
            "二线": {"low": 8000, "high": 25000, "note": "二线城市均价0.8-2.5万/㎡"},
            "三线及以下": {"low": 5000, "high": 15000, "note": "三四线城市均价0.5-1.5万/㎡"},
        }

        tier_info = avg_prices.get(tier, avg_prices["三线及以下"])
        context["市场参考"] = tier_info["note"]

        if unit_price > 0:
            if unit_price >= tier_info["high"]:
                context["价格定位"] = "🔺 高于区域均价，需确认溢价原因（学区/品质/稀缺）"
            elif unit_price <= tier_info["low"]:
                context["价格定位"] = "🔻 低于区域均价，注意产权/质量/位置问题"
            else:
                context["价格定位"] = "✅ 处于合理区间"

        return context

    def _ai_suggestion(self, city: str, tier: str, unit_price: float, year_built: int) -> str:
        """Generate AI-powered suggestion."""
        if tier in ["一线", "新一线"]:
            if year_built and year_built < 2000:
                return f"📌 {tier}城市老破小需谨慎，关注是否有拆迁/改造计划。优先考虑2010年后的次新房。"
            return f"📌 {tier}城市房产抗跌性强，但需关注限购政策和贷款利率变化。"
        else:
            if unit_price > 20000:
                return f"📌 该城市单价偏高，建议确认周边配套和学区是否匹配。"
            return f"📌 关注城市人口流入和产业布局，避免入手人口流出区域的房产。"
