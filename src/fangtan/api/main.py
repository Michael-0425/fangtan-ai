"""FastAPI application factory."""
from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from starlette.exceptions import HTTPException as StarletteHTTPException

from fangtan import __version__
from fangtan.api.middleware import RequestContextMiddleware
from fangtan.api.routes import ai, health, property
from fangtan.api.schemas import ErrorBody, ErrorResponse
from fangtan.cache import reset_cache
from fangtan.logging_config import configure_logging, get_logger
from fangtan.settings import get_settings

log = get_logger("fangtan.api")


@asynccontextmanager
async def _lifespan(app: FastAPI):  # noqa: ARG001
    configure_logging()
    log.info("api_starting", version=__version__)
    yield
    reset_cache()
    log.info("api_stopped")


def _rate_key(request: Request) -> str:
    """Use API key when provided, otherwise client IP."""
    auth = request.headers.get("authorization", "")
    if auth.lower().startswith("bearer "):
        return auth.split(" ", 1)[1].strip()
    return get_remote_address(request)


def create_app() -> FastAPI:
    """Build a configured FastAPI app."""
    settings = get_settings()
    configure_logging()

    limiter = Limiter(key_func=_rate_key, default_limits=[settings.rate_limit])

    app = FastAPI(
        title="FangTan AI",
        version=__version__,
        description=(
            "🏠 房产智脑 — AI-powered Chinese real estate analyst. "
            "REST + SSE streaming + OpenAI-compatible LLM."
        ),
        lifespan=_lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
    )

    app.state.limiter = limiter

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.add_middleware(RequestContextMiddleware)

    app.include_router(health.router)
    app.include_router(property.router)
    app.include_router(ai.router)

    @app.exception_handler(RateLimitExceeded)
    async def _ratelimit_handler(request: Request, exc: RateLimitExceeded):  # noqa: ARG001
        return JSONResponse(
            status_code=429,
            content=ErrorResponse(
                error=ErrorBody(code="rate_limited", message=f"Rate limit exceeded: {exc.detail}")
            ).model_dump(),
        )

    @app.exception_handler(StarletteHTTPException)
    async def _http_handler(request: Request, exc: StarletteHTTPException):  # noqa: ARG001
        return JSONResponse(
            status_code=exc.status_code,
            content=ErrorResponse(
                error=ErrorBody(code=f"http_{exc.status_code}", message=str(exc.detail))
            ).model_dump(),
        )

    @app.exception_handler(RequestValidationError)
    async def _validation_handler(request: Request, exc: RequestValidationError):  # noqa: ARG001
        return JSONResponse(
            status_code=422,
            content=ErrorResponse(
                error=ErrorBody(
                    code="validation_error",
                    message="Request body failed validation.",
                    details={"errors": exc.errors()},
                )
            ).model_dump(),
        )

    @app.exception_handler(Exception)
    async def _unhandled(request: Request, exc: Exception):  # noqa: ARG001
        log.exception("unhandled_exception", error=str(exc))
        return JSONResponse(
            status_code=500,
            content=ErrorResponse(
                error=ErrorBody(code="internal_error", message="Internal server error")
            ).model_dump(),
        )

    return app


app = create_app()
