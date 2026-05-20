"""Integration tests for the FastAPI surface."""
from __future__ import annotations  # noqa: F401


def test_health(api_client):
    r = api_client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["version"]
    assert body["llm_enabled"] is False  # no API key in test env
    assert body["cache_backend"] in {"memory", "none"}


def test_version(api_client):
    r = api_client.get("/version")
    assert r.status_code == 200
    assert "version" in r.json()


def test_openapi(api_client):
    r = api_client.get("/openapi.json")
    assert r.status_code == 200
    spec = r.json()
    paths = spec["paths"]
    assert "/api/v1/analyze" in paths
    assert "/api/v1/invest" in paths
    assert "/api/v1/mortgage" in paths
    assert "/api/v1/score" in paths
    assert "/api/v1/ai/advice" in paths
    assert "/api/v1/ai/chat" in paths


def test_analyze_happy_path(api_client):
    payload = {
        "city": "北京",
        "district": "朝阳",
        "price": 500,
        "area": 89,
        "bedrooms": 2,
    }
    r = api_client.post("/api/v1/analyze", json=payload)
    assert r.status_code == 200
    body = r.json()
    assert "房产基本信息" in body
    assert "价格分析" in body


def test_analyze_validation_error(api_client):
    r = api_client.post("/api/v1/analyze", json={"city": "北京", "district": "朝阳"})
    assert r.status_code == 422
    body = r.json()
    assert body["error"]["code"] == "validation_error"
    assert "errors" in body["error"]["details"]


def test_invest(api_client):
    r = api_client.post(
        "/api/v1/invest",
        json={"price": 500, "rent": 8000, "down_payment_pct": 35, "loan_rate": 3.5, "loan_years": 30},
    )
    assert r.status_code == 200
    body = r.json()
    assert "投资概览" in body
    assert "收益指标" in body
    assert "投资建议" in body


def test_mortgage_commercial(api_client):
    r = api_client.post(
        "/api/v1/mortgage",
        json={"price": 500, "down_payment_pct": 35, "loan_rate": 3.5, "loan_years": 30,
              "loan_type": "commercial"},
    )
    assert r.status_code == 200


def test_score(api_client):
    r = api_client.post(
        "/api/v1/score",
        json={"location": 85, "school": 90, "transport": 75,
              "amenity": 80, "condition": 70, "value": 65},
    )
    assert r.status_code == 200
    body = r.json()
    assert "grade" in body or any("grade" in str(k).lower() for k in body)


def test_ai_advice_fallback(api_client):
    """Without API key, advice endpoint returns rule-based fallback."""
    r = api_client.post(
        "/api/v1/ai/advice",
        json={
            "property": {"city": "北京", "district": "朝阳", "price": 500, "area": 89, "bedrooms": 2},
            "question": "这个房子值得买吗？",
        },
    )
    assert r.status_code == 200
    body = r.json()
    assert body["source"] == "fallback"
    assert "建议" in body["advice"] or "规则引擎" in body["advice"]


def test_ai_chat_fallback(api_client):
    r = api_client.post(
        "/api/v1/ai/chat",
        json={"messages": [{"role": "user", "content": "你好"}]},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["source"] == "fallback"


def test_ai_chat_requires_user_last(api_client):
    r = api_client.post(
        "/api/v1/ai/chat",
        json={"messages": [
            {"role": "user", "content": "你好"},
            {"role": "assistant", "content": "你好！"},
        ]},
    )
    assert r.status_code == 400


def test_ai_advice_stream_fallback(api_client):
    """SSE fallback still streams a payload."""
    with api_client.stream(
        "POST",
        "/api/v1/ai/advice",
        json={
            "property": {"city": "北京", "district": "朝阳", "price": 500, "area": 89, "bedrooms": 2},
            "stream": True,
        },
    ) as r:
        assert r.status_code == 200
        body = b"".join(r.iter_bytes()).decode("utf-8")
    assert "data:" in body
    assert "[DONE]" in body


def test_auth_enforced_when_keys_set(monkeypatch):
    """With API keys configured, requests without bearer get 401."""
    monkeypatch.setenv("FANGTAN_API_KEYS", "secret-key-1,secret-key-2")

    from fangtan.cache import reset_cache
    from fangtan.settings import reset_settings_cache
    reset_settings_cache()
    reset_cache()

    from fastapi.testclient import TestClient

    from fangtan.api.main import create_app

    client = TestClient(create_app())

    r = client.post("/api/v1/analyze",
                    json={"city": "北京", "district": "朝阳", "price": 500, "area": 89, "bedrooms": 2})
    assert r.status_code == 401

    r = client.post(
        "/api/v1/analyze",
        json={"city": "北京", "district": "朝阳", "price": 500, "area": 89, "bedrooms": 2},
        headers={"Authorization": "Bearer secret-key-1"},
    )
    assert r.status_code == 200


def test_request_id_in_response(api_client):
    r = api_client.get("/health")
    assert "x-request-id" in {k.lower() for k in r.headers}


def test_error_envelope_for_404(api_client):
    r = api_client.get("/api/v1/does-not-exist")
    assert r.status_code == 404
    body = r.json()
    assert "error" in body
    assert body["error"]["code"].startswith("http_")
