"""Property scoring system based on Chinese real estate criteria.

Scoring dimensions:
  - 地段 (Location)      25% - Core factor in Chinese real estate
  - 学区 (School)        20% - Education resources
  - 交通 (Transport)     15% - Subway/bus accessibility
  - 配套 (Amenities)     10% - Shopping, hospitals, parks
  - 状况 (Condition)     15% - Building age, floor, decoration
  - 价值 (Value)         15% - Price vs. market average
"""

from fangtan.config import SCORING_WEIGHTS


class PropertyScorer:
    """Score a property based on Chinese real estate criteria."""

    def score(
        self,
        location_score: float,
        school_score: float = 50,
        transport_score: float = 50,
        amenity_score: float = 50,
        condition_score: float = 50,
        value_score: float = 50,
    ) -> dict:
        """Calculate composite property score.

        Args:
            location_score: 0-100, location/district quality
            school_score: 0-100, school district quality
            transport_score: 0-100, public transport access
            amenity_score: 0-100, nearby facilities
            condition_score: 0-100, property condition
            value_score: 0-100, price competitiveness

        Returns:
            Dict with score, grade, recommendation, and breakdown.
        """
        scores = {
            "location": min(100, max(0, location_score)),
            "school": min(100, max(0, school_score)),
            "transport": min(100, max(0, transport_score)),
            "amenity": min(100, max(0, amenity_score)),
            "condition": min(100, max(0, condition_score)),
            "value": min(100, max(0, value_score)),
        }

        total = sum(scores[k] * SCORING_WEIGHTS[k] for k in scores)
        total = round(total, 1)

        grade, recommendation = self._grade(total)

        return {
            "score": total,
            "grade": grade,
            "recommendation": recommendation,
            "breakdown": {
                "综合得分": f"{total}/100",
                "等级": grade,
                "建议": recommendation,
                "分项得分": {
                    "地段(25%)": f"{scores['location']:.0f}",
                    "学区(20%)": f"{scores['school']:.0f}",
                    "交通(15%)": f"{scores['transport']:.0f}",
                    "配套(10%)": f"{scores['amenity']:.0f}",
                    "状况(15%)": f"{scores['condition']:.0f}",
                    "价值(15%)": f"{scores['value']:.0f}",
                },
            },
        }

    @staticmethod
    def _grade(score: float) -> tuple[str, str]:
        """Map score to grade and recommendation."""
        if score >= 90:
            return "A+", "🔥 优质资产，建议入手"
        elif score >= 80:
            return "A", "✅ 优秀房源，值得考虑"
        elif score >= 70:
            return "B+", "👍 良好，综合评估后决定"
        elif score >= 60:
            return "B", "⚠️ 中等，需要关注短板"
        elif score >= 50:
            return "C+", "⚡ 一般，谨慎考虑"
        elif score >= 40:
            return "C", "❌ 较差，不建议入手"
        else:
            return "D", "🚫 不推荐，存在明显缺陷"
