# 🏠 FangTan AI — 房产智脑

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![CI](https://github.com/Michael-0425/fangtan-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/Michael-0425/fangtan-ai/actions/workflows/ci.yml)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688.svg)](https://fastapi.tiangolo.com)

> **AI 驱动的中国房产分析师** — CLI + Web API + LLM 深度分析，一份代码覆盖三种使用方式。

## 🚀 为什么需要 FangTan AI？

现有房产工具要么只面向美国市场（Zillow / Redfin），要么只是简单的爬虫，**没有针对中国房地产市场的系统性分析工具**。

| 特性 | 现有方案 | FangTan AI |
|------|---------|-----------|
| 中国市场 | ❌ 不支持 | ✅ 城市分级、学区评分、限购政策 |
| 评分体系 | 通用 | 中国特色 (地段+学区+交通) |
| 贷款计算 | 美国 mortgage | 中国 (商业+公积金+组合贷) |
| LLM 集成 | 部分有 | ✅ OpenAI / DeepSeek / Qwen / Moonshot 一键切换 |
| 部署形态 | CLI 或 SaaS | ✅ CLI + REST API + Docker |
| 开源 | 部分闭源 | ✅ MIT 完全开源 |

---

## ✨ v0.2 新增

- 🌐 **FastAPI Web 服务** — 4 个房产端点 + LLM 建议 + 多轮对话
- 🤖 **OpenAI 兼容 LLM 层** — 同一份代码切换 OpenAI / DeepSeek / Qwen / Moonshot
- ⚡ **SSE 流式输出** — 前端逐字渲染 AI 分析
- 🐳 **Docker 化** — `docker compose up` 起 API + Redis
- 🔑 **可选 API Key 鉴权 + 限流**（slowapi）
- 📦 **可选 Redis 缓存** — LLM 响应缓存 24h
- 📝 **结构化日志**（structlog，JSON 输出可选）
- ✅ **CI/CD** — GitHub Actions 矩阵测试（Py 3.10/3.11/3.12）+ Docker 构建
- 🧪 **30+ 测试用例**，未配置 LLM 也能在本地完整跑通

---

## 📦 安装

```bash
git clone https://github.com/Michael-0425/fangtan-ai.git
cd fangtan-ai

# 开发安装（含测试工具）
pip install -e ".[dev]"

# 启用 Redis 缓存（可选）
pip install -e ".[dev,redis]"
```

复制环境变量模板：

```bash
cp .env.example .env
# 编辑 .env 填入 FANGTAN_OPENAI_API_KEY（可选，不填走规则引擎）
```

---

## 🎮 CLI 用法

### 房产分析

```bash
fangtan analyze --city 北京 --district 朝阳 \
    --price 500 --area 89 --bedrooms 2 --floor 中 --year 2015
```

### 投资分析

```bash
fangtan invest --price 500 --rent 8000 \
    --down-payment 35 --rate 3.5 --years 30 --appreciation 3
```

### 房贷计算（含组合贷）

```bash
fangtan mortgage --price 500 --down-payment 35 \
    --rate 3.5 --years 30 --loan-type combined --fund-amount 80
```

### 房产评分

```bash
fangtan score --location 85 --school 90 --transport 75 \
    --amenity 80 --condition 70 --value 65
```

### 🤖 LLM 智能建议（v0.2 新增）

```bash
# 流式输出
fangtan ai --city 上海 --district 浦东 \
    --price 800 --area 120 --bedrooms 3 \
    --question "刚需家庭值得入手吗？" --stream

# 未设置 API key 时自动 fallback 到规则引擎，开箱可用
```

### 🌐 启动 Web API（v0.2 新增）

```bash
fangtan serve --host 0.0.0.0 --port 8000 --reload
# 浏览器打开 http://localhost:8000/docs
```

---

## 🌐 HTTP API

完整示例见 [`docs/api-examples.md`](docs/api-examples.md)。

```bash
# 基础分析
curl -s http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{"city":"北京","district":"朝阳","price":500,"area":89,"bedrooms":2}'

# LLM 建议（SSE 流式）
curl -N http://localhost:8000/api/v1/ai/advice \
  -H "Content-Type: application/json" \
  -d '{"property":{"city":"上海","district":"浦东","price":800,"area":120,"bedrooms":3},
       "question":"自住为主，需要考虑学区吗？","stream":true}'
```

| 端点 | 方法 | 说明 |
|---|---|---|
| `/health` · `/version` | GET | 健康检查 / 版本 |
| `/docs` · `/redoc` · `/openapi.json` | GET | API 文档 |
| `/api/v1/analyze` | POST | 房产分析 |
| `/api/v1/invest` | POST | 投资回报 |
| `/api/v1/mortgage` | POST | 房贷计算 |
| `/api/v1/score` | POST | 六维度评分 |
| `/api/v1/ai/advice` | POST | LLM 综合建议（可流式） |
| `/api/v1/ai/chat` | POST | 无状态多轮对话（可流式） |

---

## 🐳 Docker 部署

```bash
# 起 API + Redis
docker compose up --build

# 只起 API（无 Redis 缓存）
docker build -t fangtan-ai .
docker run -p 8000:8000 \
  -e FANGTAN_OPENAI_API_KEY=$FANGTAN_OPENAI_API_KEY \
  fangtan-ai
```

健康检查内置（每 30s 探测 `/health`）。

---

## 🐍 Python API

```python
from fangtan.agents.property_analyzer import PropertyAnalyzer
from fangtan.agents.investment_analyzer import InvestmentAnalyzer
from fangtan.scoring.scorer import PropertyScorer
from fangtan.llm import get_llm_client, build_advice_prompt

# 1. 直接调用现有 agents（同步、无网络）
analyzer = PropertyAnalyzer()
result = analyzer.analyze(city="北京", district="朝阳", price=500, area=89, bedrooms=2)

# 2. 调 LLM 拿到自然语言建议
llm = get_llm_client()
if llm.enabled:
    prompt = build_advice_prompt(result, user_question="这套适合自住吗？")
    for delta in llm.stream(prompt):
        print(delta, end="", flush=True)
```

---

## 🏗️ 架构

```
fangtan-ai/
├── src/fangtan/
│   ├── agents/              # 业务引擎（房产 / 投资 / 房贷）
│   ├── scoring/             # 六维度评分
│   ├── data/                # 数据模型
│   ├── llm/                 # OpenAI 兼容客户端 + 提示词
│   ├── cache/               # 抽象缓存（内存 / Redis / 无）
│   ├── api/                 # FastAPI 应用
│   │   ├── routes/          #   /health, /property, /ai
│   │   ├── auth.py          #   Bearer-token 鉴权（可选）
│   │   ├── middleware.py    #   request_id + 结构化日志
│   │   └── main.py          #   app factory
│   ├── settings.py          # Pydantic-Settings 集中配置
│   ├── logging_config.py    # structlog 配置
│   ├── config.py            # 城市分级 / LPR / 公积金常量
│   └── cli.py               # argparse + ai / serve 子命令
├── tests/                   # pytest（30+ 用例，不依赖外网）
├── docs/                    # 静态着陆页 + API 示例
├── examples/                # 端到端调用示例
├── Dockerfile               # 多阶段 build，非 root 运行
├── docker-compose.yml       # api + redis
└── .github/workflows/ci.yml # Py 3.10/3.11/3.12 矩阵 + 镜像构建
```

---

## 🧪 测试

```bash
pytest                          # 跑所有用例
pytest --cov=fangtan            # 含覆盖率
ruff check src tests            # lint
```

CI 默认不调用 LLM（`FANGTAN_OPENAI_API_KEY` 为空），走 fallback 路径，所以 fork 后能直接跑通。

---

## 🔧 配置项一览

所有配置统一通过 `FANGTAN_` 前缀的环境变量或 `.env` 文件提供，详见 [`.env.example`](.env.example)：

| 变量 | 默认值 | 说明 |
|---|---|---|
| `FANGTAN_OPENAI_API_KEY` | `""` | LLM key，留空 → fallback 规则引擎 |
| `FANGTAN_OPENAI_BASE_URL` | `https://api.openai.com/v1` | OpenAI 兼容端点 |
| `FANGTAN_OPENAI_MODEL` | `gpt-4o-mini` | 模型名 |
| `FANGTAN_API_KEYS` | `""` | 逗号分隔；空 → 不鉴权 |
| `FANGTAN_CORS_ORIGINS` | `*` | 跨域白名单 |
| `FANGTAN_RATE_LIMIT` | `60/minute` | slowapi 限流规则 |
| `FANGTAN_CACHE_BACKEND` | `memory` | `memory` / `redis` / `none` |
| `FANGTAN_REDIS_URL` | `redis://localhost:6379/0` | Redis 连接 |
| `FANGTAN_LOG_LEVEL` | `INFO` | DEBUG/INFO/WARNING/ERROR |
| `FANGTAN_LOG_JSON` | `false` | 生产建议 `true` |

---

## 🗺️ 路线图

- [x] CLI 工具（房产 / 投资 / 房贷 / 评分）
- [x] **Web API（FastAPI + SSE 流式）** ← v0.2
- [x] **LLM 深度分析（OpenAI 兼容）** ← v0.2
- [x] **Docker + CI** ← v0.2
- [ ] 贝壳/链家数据集成
- [ ] 小区对比功能
- [ ] 政策数据库（限购/限贷/限售）
- [ ] 价格趋势可视化
- [ ] 微信小程序集成

---

## 🤝 贡献

欢迎 PR！特别是：

- 🏠 新增城市数据
- 📊 数据源集成
- 🤖 提示词工程优化（让 AI 建议更专业）
- 🌐 多语言支持

---

## 📄 许可证

MIT License — 自由使用、修改、分发

> Made with ❤️ for Chinese real estate investors and buyers
