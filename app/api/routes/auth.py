from datetime import timedelta

from fastapi import APIRouter, HTTPException, status

from app.core.config import settings
from app.core.security import create_access_token
from app.schemas.auth import LoginRequest, TokenResponse


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest):
    try:
        if payload.username != settings.app_username or payload.password != settings.app_password:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password",
            )
        token = create_access_token(
            subject=payload.username,
            expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
        )
        return TokenResponse(access_token=token)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Unexpected authentication error") from exc


@router.post("/temp-login", response_model=TokenResponse)
def temp_login():
    """
    Temporary local login for development/demo usage.
    This bypasses username/password checks but still returns a valid JWT
    so protected endpoints keep working as normal.
    """
    try:
        if not settings.allow_temp_login:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Temporary login is disabled",
            )
        token = create_access_token(
            subject="temp-user",
            expires_delta=timedelta(minutes=settings.access_token_expire_minutes),
        )
        return TokenResponse(access_token=token)
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to create temporary login token") from exc
