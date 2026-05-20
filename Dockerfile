# syntax=docker/dockerfile:1.6
ARG PYTHON_VERSION=3.11

# ── builder ──────────────────────────────────────────────────────────
FROM python:${PYTHON_VERSION}-slim AS builder

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /build

RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml README.md ./
COPY src ./src

RUN pip install --upgrade pip wheel \
    && pip wheel --wheel-dir /wheels .

# ── runtime ──────────────────────────────────────────────────────────
FROM python:${PYTHON_VERSION}-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    FANGTAN_API_HOST=0.0.0.0 \
    FANGTAN_API_PORT=8000 \
    FANGTAN_LOG_JSON=true

RUN groupadd --system --gid 1000 fangtan \
 && useradd  --system --uid 1000 --gid fangtan --create-home fangtan

WORKDIR /app

COPY --from=builder /wheels /wheels
RUN pip install --no-index --find-links=/wheels fangtan-ai \
    && rm -rf /wheels

USER fangtan

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request,sys; \
sys.exit(0 if urllib.request.urlopen('http://localhost:8000/health',timeout=2).status==200 else 1)"

CMD ["fangtan", "serve", "--host", "0.0.0.0", "--port", "8000"]
