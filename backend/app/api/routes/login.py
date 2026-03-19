from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session
from redis import Redis

from backend.app.schemas.user import UserLogin
from backend.app.dependencies.database import get_db
from backend.app.dependencies.redis import get_redis
from backend.app.core.ratelimit import limiter
from backend.app.services.auth_service import AuthService

router = APIRouter()


@router.post("/")
@limiter.limit("7/minute")
def login(
        request: Request,
        response: Response,
        user_data: UserLogin,
        db: Session = Depends(get_db),
        redis: Redis = Depends(get_redis)
):
    auth_service = AuthService(db, redis)

    access_token, refresh_token = auth_service.authenticate_user(
        email=user_data.email,
        password=user_data.password,
        ip=request.client.host,
        ua=request.headers.get("user-agent", "Unknown")
    )

    response.set_cookie(
        key="access_token",
        value=access_token,
        httponly=True,
        max_age=1800,  # 30 min
        samesite="lax",
        secure=True,
    )

    response.set_cookie(
        key="refresh_token",
        value=refresh_token,
        httponly=True,
        max_age=604800,  # 7 dias
        samesite="lax",
        secure=True,
    )

    return {"message": "Login realizado com sucesso"}


@router.post("/logout")
def logout(
        request: Request,
        response: Response,
        db: Session = Depends(get_db),
        redis: Redis = Depends(get_redis)
):
    refresh_token = request.cookies.get("refresh_token")

    auth_service = AuthService(db, redis)
    auth_service.logout(refresh_token)

    response.delete_cookie(
        key="access_token",
        httponly=True,
        samesite="lax",
        secure=True
    )
    response.delete_cookie(
        key="refresh_token",
        httponly=True,
        samesite="lax",
        secure=True
    )

    return {"message": "Logout realizado com sucesso"}