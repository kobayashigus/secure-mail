from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session
from redis import Redis
from backend.app.dependencies.database import get_db
from backend.app.dependencies.redis import get_redis
from backend.app.services.auth_service import AuthService
from backend.app.core.config import settings

router = APIRouter()


@router.post("/refresh")
def refresh_access_token(
        request: Request,
        response: Response,
        db: Session = Depends(get_db),
        redis: Redis = Depends(get_redis)
):
    refresh_token_raw = request.cookies.get("refresh_token")

    if not refresh_token_raw:
        raise HTTPException(
            status_code=401,
            detail="Sessão expirada ou Refresh Token ausente"
        )

    auth_service = AuthService(db, redis)

    new_access, new_refresh = auth_service.refresh_session(
        refresh_token_raw=refresh_token_raw,
        ip=request.client.host,
        ua=request.headers.get("user-agent", "Unknown")
    )

    response.set_cookie(
        key="access_token",
        value=new_access,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES
    )

    response.set_cookie(
        key="refresh_token",
        value=new_refresh,
        httponly=True,
        secure=True,
        samesite="lax",
        max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS
    )

    return {"message": "Sessão renovada com sucesso"}