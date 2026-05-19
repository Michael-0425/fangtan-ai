"""Data models for properties."""
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Property:
    """Represents a Chinese residential property."""
    city: str
    district: str
    community: str = ""
    price: float = 0.0        # 总价 (万元)
    unit_price: float = 0.0   # 单价 (元/㎡)
    area: float = 0.0         # 建筑面积 (㎡)
    usable_area: float = 0.0  # 套内面积 (㎡)
    bedrooms: int = 0
    bathrooms: int = 1
    floor_level: str = ""     # 低/中/高
    total_floors: int = 0
    year_built: Optional[int] = None
    orientation: str = ""     # 朝向
    decoration: str = ""      # 装修
    property_type: str = "住宅"  # 住宅/公寓/别墅
    has_elevator: bool = True
    plot_ratio: float = 0.0   # 容积率
    green_ratio: float = 0.0  # 绿化率

    @property
    def price_per_sqm(self) -> float:
        """Price per square meter (元/㎡)."""
        if self.area > 0:
            return self.price * 10000 / self.area
        return 0.0

    @property
    def usable_ratio(self) -> float:
        """得房率 = 套内面积 / 建筑面积."""
        if self.area > 0 and self.usable_area > 0:
            return self.usable_area / self.area
        return 0.0


@dataclass
class AnalysisResult:
    """Result of a property analysis."""
    score: float = 0.0
    grade: str = ""
    recommendation: str = ""
    details: dict = field(default_factory=dict)
    risks: list = field(default_factory=list)
    suggestions: list = field(default_factory=list)
