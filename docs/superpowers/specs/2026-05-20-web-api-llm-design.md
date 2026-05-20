# FangTan AI v0.2 — Web API + LLM 深度分析

**Date:** 2026-05-20
**Scope:** 将 v0.1 CLI 工具升级为 CLI + Web API + LLM 智能分析三位一体的开源服务。

## 1. 目标

1. 抽出 LLM 客户端层，OpenAI 兼容（同一份代码切换 OpenAI / DeepSeek / Qwen / Moonshot）
2. 新增 FastAPI Web 服务，提供 REST + SSE 流式响应
3. CLI 新增 `fangtan ai`（LLM 购房建议）与 `fangtan serve`（启动 API）
4. 完整工程化：Pydantic 设置、缓存、限流、鉴权、结构化日志、CI、Docker

## 2. 目录结构（增量）

```
src/fangtan/
├── agents/                       # 保留
├── scoring/                      # 保留
├── data/                         # 保留
├── config.py                     # 保留
├── cli.py                        # 新增 ai/serve 子命令
├── settings.py                   # 新增：Pydantic-Settings
├── logging_config.py             # 新增：structlog 配置
├── llm/
│   ├── client.py                 # OpenAI 兼容客户端（同步 + 异步 + 流式）
│   └── prompts.py                # 房产分析专家系统提示词
├── cache/
│   ├── base.py                   # CacheBackend 抽象
│   ├── memory.py                 # InMemoryCache（默认，无依赖）
│   └── redis_backend.py          # Redis 实现（可选）
└── api/
    ├── main.py                   # FastAPI app factory
    ├── deps.py                   # 依赖注入
    ├── middleware.py             # 请求日志 + CORS + request_id
    ├── auth.py                   # 可选 API Key 鉴权
    ├── schemas.py                # Pydantic I/O 模型
    └── routes/
        ├── health.py             # /health, /version
        ├── property.py           # /api/v1/{analyze,score,invest,mortgage}
        └── ai.py                 # /api/v1/ai/{advice,chat}

tests/
├── test_api.py
├── test_llm.py
├── test_cache.py
└── conftest.py

docs/index.html                   # 静态着陆页
docs/api-examples.md
Dockerfile
docker-compose.yml                # api + redis
.github/workflows/ci.yml
.dockerignore
```

## 3. 关键设计

### LLM 客户端
- 用 `openai>=1.0` SDK，构造时传入 `api_key + base_url`，`.env` 切换 provider
- 暴露 `complete(prompt, *, stream=False)` 与 `astream_chat(messages)`
- 未配置 API key 时 fallback 到规则引擎（现有 `_ai_suggestion`），保证开源开箱可用、CI 不依赖外网
- 提示词集中在 `llm/prompts.py`，"中国房产分析师"系统人设 + 房产 JSON 上下文

### API
- `/api/v1/{analyze,score,invest,mortgage}` 复用现有 agents/scoring，零业务改动
- `/api/v1/ai/advice` SSE 流式输出
- `/api/v1/ai/chat` 无状态多轮：`messages` + `property_context` 由调用方持有
- `/health`、`/version` 不限流、不鉴权
- 鉴权：`Authorization: Bearer <key>`，`FANGTAN_API_KEYS` 为空时禁用
- 限流：`slowapi`，默认 60/min
- 异常：统一 `{"error": {"code": ..., "message": ...}}`

### 缓存
- `CacheBackend` 抽象：`async get/set/delete`，键 = SHA256(prompt + model)
- 默认 `InMemoryCache`（`cachetools.TTLCache`）
- Redis 仅在 `FANGTAN_CACHE_BACKEND=redis` 时启用，`[redis]` extras

### 配置
- `pydantic-settings`，自动加载 `.env`
- 字段：`openai_api_key/base_url/model`、`api_keys`、`cache_backend`、`redis_url`、`rate_limit`、`log_level`、`cors_origins`

### 日志
- `structlog` JSON 输出，每条请求带 `request_id`、`path`、`status`、`duration_ms`

### Docker / CI
- `python:3.11-slim` 基底，多阶段 build
- `docker-compose.yml` 起 api + redis
- GitHub Actions：`ruff` + `pytest --cov`，Python 3.10/3.11/3.12 矩阵
- CI 不调用真实 LLM（不设 key，走 fallback）

## 4. 依赖

核心：`fastapi`、`uvicorn[standard]`、`openai>=1.0`、`pydantic-settings`、`structlog`、`slowapi`、`sse-starlette`、`cachetools`、`httpx`

extras：`[redis]: redis>=5`；`[dev]: pytest, pytest-asyncio, pytest-cov, ruff, httpx`

## 5. 向后兼容

- 保留所有现有 API：4 个 CLI 命令一行不删
- `agents/`、`scoring/`、`data/` 不动
- `config.py` 保留，被 `settings.py` 引用

## 6. 不做的事

- 贝壳/链家爬虫
- 小程序 / 前端 SPA
- 政策数据库
- 数据库持久化（API 无状态）
