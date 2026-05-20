# FangTan AI HTTP API — 使用示例

> Base URL: `http://localhost:8000` (本地) · 启动命令：`fangtan serve` 或 `docker compose up`

## 鉴权

未配置 `FANGTAN_API_KEYS` 时，API 处于开放模式。配置后所有 `/api/v1/*` 接口需要：

```http
Authorization: Bearer <your-api-key>
```

`/health`、`/version`、`/docs`、`/openapi.json` 永远不需要鉴权。

## 限流

默认 `60/minute`，按 API key 或 IP 计数。超出返回 `429`，响应体：

```json
{"error": {"code": "rate_limited", "message": "Rate limit exceeded: 60 per 1 minute"}}
```

## 端点列表

| Method | Path | 说明 |
|---|---|---|
| GET | `/health` | 健康检查 + 元数据 |
| GET | `/version` | 版本号 |
| GET | `/docs` | Swagger UI |
| GET | `/redoc` | ReDoc |
| POST | `/api/v1/analyze` | 房产基本分析（城市分级 / 价格定位） |
| POST | `/api/v1/invest` | 投资回报（毛/净收益率、5 年持有 ROI） |
| POST | `/api/v1/mortgage` | 房贷计算（商贷/公积金/组合） |
| POST | `/api/v1/score` | 六维度评分 |
| POST | `/api/v1/ai/advice` | LLM 综合建议（支持 `stream=true` SSE） |
| POST | `/api/v1/ai/chat` | 无状态多轮对话（支持 SSE） |

---

## curl 示例

### 房产分析

```bash
curl -s http://localhost:8000/api/v1/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "city": "北京", "district": "朝阳", "community": "望京 SOHO",
    "price": 500, "area": 89, "bedrooms": 2,
    "floor": "中", "year_built": 2015
  }' | jq
```

### 投资分析

```bash
curl -s http://localhost:8000/api/v1/invest \
  -H "Content-Type: application/json" \
  -d '{"price": 500, "rent": 8000, "down_payment_pct": 35, "loan_rate": 3.5,
       "loan_years": 30, "appreciation_pct": 3}' | jq
```

### 房贷（组合贷）

```bash
curl -s http://localhost:8000/api/v1/mortgage \
  -H "Content-Type: application/json" \
  -d '{"price": 500, "down_payment_pct": 35, "loan_rate": 3.5, "loan_years": 30,
       "loan_type": "combined", "fund_amount": 80}' | jq
```

### LLM 建议（非流式）

```bash
curl -s http://localhost:8000/api/v1/ai/advice \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_KEY" \
  -d '{
    "property": {"city": "北京", "district": "朝阳", "price": 500, "area": 89, "bedrooms": 2},
    "question": "这个房子是自住好还是投资好？"
  }' | jq
```

### LLM 建议（SSE 流式）

```bash
curl -N http://localhost:8000/api/v1/ai/advice \
  -H "Content-Type: application/json" \
  -d '{
    "property": {"city": "上海", "district": "浦东", "price": 800, "area": 120, "bedrooms": 3},
    "question": "三个孩子的家庭买房应该关注什么？",
    "stream": true
  }'
```

### 多轮对话

```bash
curl -s http://localhost:8000/api/v1/ai/chat \
  -H "Content-Type: application/json" \
  -d '{
    "property_context": {"city": "杭州", "district": "西湖", "price": 600, "area": 100, "bedrooms": 3},
    "messages": [
      {"role": "user", "content": "我是首套刚需，月入 3 万"},
      {"role": "assistant", "content": "好的，我了解了你的基本情况。"},
      {"role": "user", "content": "这套房子的月供我能负担吗？"}
    ]
  }' | jq
```

---

## Python 客户端示例

```python
import httpx

BASE = "http://localhost:8000"
HEADERS = {"Authorization": "Bearer YOUR_KEY"}  # 可选

r = httpx.post(
    f"{BASE}/api/v1/analyze",
    headers=HEADERS,
    json={"city": "深圳", "district": "南山", "price": 1200, "area": 95, "bedrooms": 3},
)
print(r.json())

# 流式 LLM
with httpx.stream(
    "POST",
    f"{BASE}/api/v1/ai/advice",
    json={
        "property": {"city": "深圳", "district": "南山", "price": 1200, "area": 95, "bedrooms": 3},
        "stream": True,
    },
    timeout=None,
) as resp:
    for line in resp.iter_lines():
        if line.startswith("data: "):
            print(line[6:], end="", flush=True)
```

---

## 错误体

所有错误统一形如：

```json
{
  "error": {
    "code": "validation_error",
    "message": "Request body failed validation.",
    "details": {"errors": [...]}
  }
}
```

| `code` | HTTP | 说明 |
|---|---|---|
| `validation_error` | 422 | 请求体格式或字段约束不满足 |
| `http_401` | 401 | 鉴权失败 |
| `http_404` | 404 | 路由不存在 |
| `rate_limited` | 429 | 触发限流 |
| `internal_error` | 500 | 服务端未捕获异常 |
| (上游错误) | 502 | LLM 服务不可用（chat 非流式才会冒泡） |
