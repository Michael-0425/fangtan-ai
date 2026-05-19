# 🏠 FangTan AI — 房产智脑

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](https://github.com/Michael-0425/fangtan-ai/pulls)

> **AI-powered Chinese real estate analyst** — 用 AI 分析中国房产的智能助手

## 🚀 为什么需要 FangTan AI？

现有房产工具要么只面向美国市场（Zillow/Redfin），要么只是简单的爬虫，**没有针对中国房地产市场的系统性分析工具**。

FangTan AI 填补这个空白：

| 特性 | 现有方案 | FangTan AI |
|------|---------|-----------|
| 中国市场 | ❌ 不支持 | ✅ 城市分级、学区评分、限购政策 |
| 数据源 | 美国 (Zillow) | 中国 (贝壳/链家/安居客) |
| 评分体系 | 通用 | 中国特色 (地段+学区+交通) |
| 贷款计算 | 美国 mortgage | 中国 (商业+公积金+组合贷) |
| AI 集成 | 部分有 | 深度集成 LLM 分析 |
| 开源 | 部分闭源 | ✅ MIT 完全开源 |

## ✨ 功能

### 📊 房产分析 (`fangtan analyze`)
- 城市分级定位（一线/新一线/二线）
- 市场价格对标分析
- AI 购房建议

### 💰 投资回报计算 (`fangtan invest`)
- 毛/净收益率
- 现金流分析
- 5年持有期预测
- ROI 年化计算

### 🏦 房贷计算器 (`fangtan mortgage`)
- 商业贷款 / 公积金贷款 / 组合贷款
- 等额本息 vs 等额本金对比
- LPR 利率自动参考

### ⭐ 房产评分系统 (`fangtan score`)
- 六维度综合评分（满分100）
- 地段(25%) + 学区(20%) + 交通(15%) + 配套(10%) + 状况(15%) + 价值(15%)
- A+ ~ D 等级评定

## 📦 安装

```bash
# 从源码安装
git clone https://github.com/Michael-0425/fangtan-ai.git
cd fangtan-ai
pip install -e ".[dev]"

# 或直接使用
cd fangtan-ai
pip install -e .
```

## 🎮 快速开始

### 1. 房产分析

```bash
# 分析北京朝阳一套 500万的 89平 两居室
fangtan analyze --city 北京 --district 朝阳 \
    --price 500 --area 89 --bedrooms 2 --floor 中 --year 2015

# JSON 输出
fangtan analyze --city 上海 --district 浦东 \
    --price 800 --area 120 --bedrooms 3 --json
```

**示例输出：**
```
==================================================
  房产基本信息: {'城市': '北京（一线）', '区域': '朝阳', '小区': '未指定', '总价': '500万元', '面积': '89㎡', '户型': '2居室', '楼层': '中', '建造年份': 2015}
  价格分析: {'单价': '56180元/㎡', '每居室均价': '250.0万元', '城市能级': '一线', '市场参考': '一线城市均价4-10万/㎡', '价格定位': '✅ 处于合理区间'}
  AI建议: 📌 一线城市房产抗跌性强，但需关注限购政策和贷款利率变化。
  注意: 以上分析基于市场基准数据，实际价值需结合实地看房和最新成交数据。
==================================================
```

### 2. 投资分析

```bash
# 500万的房子，月租8000元，首付35%，利率3.5%，贷30年
fangtan invest --price 500 --rent 8000 \
    --down-payment 35 --rate 3.5 --years 30 --appreciation 3
```

### 3. 房贷计算

```bash
# 商业贷款
fangtan mortgage --price 500 --down-payment 35 --rate 3.5 --years 30

# 组合贷款（公积金+商业）
fangtan mortgage --price 500 --down-payment 35 \
    --rate 3.5 --years 30 --loan-type combined --fund-amount 80
```

### 4. 房产评分

```bash
# 给房源打分（0-100）
fangtan score --location 85 --school 90 --transport 75 \
    --amenity 80 --condition 70 --value 65
```

### 5. Python API

```python
from fangtan.agents.property_analyzer import PropertyAnalyzer
from fangtan.agents.investment_analyzer import InvestmentAnalyzer
from fangtan.scoring.scorer import PropertyScorer

# 分析房产
analyzer = PropertyAnalyzer()
result = analyzer.analyze(
    city="北京", district="朝阳", price=500, area=89, bedrooms=2
)
print(result)

# 投资评估
investor = InvestmentAnalyzer()
roi = investor.analyze(
    purchase_price=500, monthly_rent=8000,
    down_payment_pct=0.35, loan_rate=0.035
)
print(roi["投资建议"])

# 评分
scorer = PropertyScorer()
score = scorer.score(location=85, school=90, transport=75)
print(score["grade"])  # A
```

## 🏗️ 架构

```
fangtan-ai/
├── src/fangtan/
│   ├── agents/              # AI 分析引擎
│   │   ├── property_analyzer.py    # 房产分析
│   │   ├── investment_analyzer.py  # 投资分析
│   │   └── mortgage_analyzer.py    # 房贷计算
│   ├── scoring/
│   │   └── scorer.py              # 评分系统
│   ├── data/
│   │   └── models.py              # 数据模型
│   ├── config.py                  # 城市分级/利率配置
│   └── cli.py                     # 命令行界面
├── tests/
├── examples/
└── pyproject.toml
```

## 🗺️ 路线图

- [x] CLI 工具（房产分析、投资评估、房贷计算、评分）
- [ ] 贝壳/链家数据集成
- [ ] AI 深度分析（LLM 驱动的购房建议）
- [ ] 小区对比功能
- [ ] 政策数据库（限购/限贷/限售）
- [ ] 价格趋势可视化
- [ ] Web API 服务
- [ ] 微信小程序集成

## 🤝 贡献

欢迎 PR！特别是：
- 🏠 新增城市数据
- 📊 数据源集成（贝壳/链家/安居客）
- 🤖 AI 分析能力增强
- 🌐 多语言支持
- 📱 Web/小程序开发

## 📄 许可证

MIT License — 自由使用、修改、分发

## ⭐ 支持

如果这个项目对你有帮助，点个 Star 吧！🌟

---

> Made with ❤️ for Chinese real estate investors and buyers
