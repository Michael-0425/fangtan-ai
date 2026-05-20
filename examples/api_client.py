"""End-to-end example: call the FangTan AI HTTP API from Python.

Run the server first:
    fangtan serve --host 0.0.0.0 --port 8000

Then:
    python examples/api_client.py
"""
from __future__ import annotations

import os

import httpx

BASE = os.environ.get("FANGTAN_API_BASE", "http://localhost:8000")
API_KEY = os.environ.get("FANGTAN_API_KEY", "")
HEADERS = {"Authorization": f"Bearer {API_KEY}"} if API_KEY else {}


def section(title: str) -> None:
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def main() -> None:
    with httpx.Client(base_url=BASE, headers=HEADERS, timeout=30) as client:
        section("Health")
        print(client.get("/health").json())

        section("Property analysis (Beijing / Chaoyang)")
        r = client.post("/api/v1/analyze", json={
            "city": "北京", "district": "朝阳", "community": "望京 SOHO",
            "price": 500, "area": 89, "bedrooms": 2, "floor": "中", "year_built": 2015,
        })
        print(r.json())

        section("Investment ROI")
        r = client.post("/api/v1/invest", json={
            "price": 500, "rent": 8000, "down_payment_pct": 35,
            "loan_rate": 3.5, "loan_years": 30, "appreciation_pct": 3,
        })
        print(r.json())

        section("Mortgage (combined loan)")
        r = client.post("/api/v1/mortgage", json={
            "price": 500, "down_payment_pct": 35, "loan_rate": 3.5,
            "loan_years": 30, "loan_type": "combined", "fund_amount": 80,
        })
        print(r.json())

        section("AI advice (non-streaming)")
        r = client.post("/api/v1/ai/advice", json={
            "property": {"city": "上海", "district": "浦东", "price": 800,
                         "area": 120, "bedrooms": 3},
            "question": "这套适合三口之家自住吗？",
        })
        print(r.json())

    section("AI advice (SSE stream)")
    with httpx.stream(
        "POST",
        f"{BASE}/api/v1/ai/advice",
        headers=HEADERS,
        json={
            "property": {"city": "深圳", "district": "南山", "price": 1200,
                         "area": 95, "bedrooms": 3},
            "question": "改善型家庭买这套合适吗？",
            "stream": True,
        },
        timeout=None,
    ) as resp:
        for line in resp.iter_lines():
            if line.startswith("data: "):
                print(line[6:], end="", flush=True)
        print()


if __name__ == "__main__":
    main()
