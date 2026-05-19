"""Configuration and constants for Chinese real estate."""

# City tier classification
CITY_TIERS = {
    "一线": ["北京", "上海", "广州", "深圳"],
    "新一线": ["成都", "杭州", "重庆", "西安", "苏州", "武汉", "南京",
               "天津", "郑州", "长沙", "东莞", "青岛", "宁波", "佛山", "合肥"],
    "二线": ["福州", "厦门", "济南", "大连", "无锡", "昆明", "沈阳",
             "南昌", "贵阳", "南宁", "哈尔滨", "长春", "石家庄", "太原", "兰州"],
}

def get_city_tier(city: str) -> str:
    """Get the tier for a given city."""
    for tier, cities in CITY_TIERS.items():
        if city in cities:
            return tier
    return "三线及以下"


# LPR rates (Loan Prime Rate) - 2024/2025 approximate
LPR_1Y = 3.1   # 1-year LPR
LPR_5Y = 3.6   # 5-year+ LPR (mortgage benchmark)

# Provident fund loan rates (2024)
FUND_RATE_5Y = 2.85  # 5-year+ 公积金利率
FUND_RATE_UNDER_5Y = 2.35

# Max provident fund loan limits by city (万元)
FUND_LOAN_LIMITS = {
    "北京": 120, "上海": 100, "广州": 100, "深圳": 90,
    "杭州": 100, "南京": 100, "成都": 80, "重庆": 80,
    "苏州": 90, "武汉": 90, "郑州": 80, "西安": 85,
}
DEFAULT_FUND_LIMIT = 70

# Minimum down payment ratios (2024 policy)
MIN_DOWN_PAYMENT = {
    "first_home": 0.15,   # 首套房最低15%
    "second_home": 0.25,  # 二套房最低25%
}

# Scoring weights (Chinese real estate priorities)
SCORING_WEIGHTS = {
    "location": 0.25,      # 地段 - most important in China
    "school": 0.20,        # 学区 - crucial for families
    "transport": 0.15,     # 交通 - subway proximity
    "amenity": 0.10,       # 配套 - shopping, hospitals
    "condition": 0.15,     # 房屋状况
    "value": 0.15,         # 性价比
}
