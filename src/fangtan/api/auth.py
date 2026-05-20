"""API key bearer-token authentication. Disabled when no keys configured."""
from __future__ import annotations

from fastapi import Depends, Header, HTTPException, status

from fangtan.api.deps import settings_dep
from fangtan.settings import Settings


async def require_api_key(
    authorization: str | None = Header(default=None),
    s: Settings = Depends(settings_dep),
) -> str | None:
    """FastAPI dependency that validates ``Authorization: Bearer <key>``.

    If ``FANGTAN_API_KEYS`` is empty, auth is disabled and this returns ``None``.
    """
    if not s.auth_enabled:
        return None

    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing bearer token",
            headers={"WWW-Authenticate": "Bearer"},
        )
    token = authorization.split(" ", 1)[1].strip()
    if token not in s.api_keys:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return token
