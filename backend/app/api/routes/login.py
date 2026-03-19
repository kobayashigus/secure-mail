from fastapi import APIRouter, Depends, HTTPException, status, Request, Response
from sqlalchemy.orm import Session
from redis import Redis

from backend.app.schemas.user import UserLogin
from backend.app.core.security import verify_password, create_refresh_token, create_access_token
from backend.app.dependencies.database import get_db
from backend.app.models.user import User
from backend.app.core.ratelimit import limiter
from backend.app.dependencies.redis import get_redis
from backend.app.core.logger import logger

router = APIRouter()

@router.post("/")
@limiter.limit("7/minute")
def login(
        request: Request,
        response: Response,
        user_data: UserLogin,
        db: Session = Depends(get_db),
        redis_conn: Redis = Depends(get_redis)
):
    ip = request.client.host
    ua = request.headers.get("user-agent", "Unknown")

    retry_key = f"login_retries:{user_data.email}"

    retries = redis_conn.get(retry_key)
    if retries and int(retries) >= 5:
        logger.warning(f"Possivel tentativa de Brute Force detectada: {user_data.email} do IP {request.client.host}")
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="Muitas tentativas de senha errada. Tente novamente em 10 minutos."
        )

    db_user = db.query(User).filter(User.email == user_data.email).first()

    if not db_user or not verify_password(user_data.password, db_user.password):
        logger.warning(f"FALHA DE LOGIN | Email: {user_data.email} | IP: {ip} | UA: {ua}")

        redis_conn.incr(retry_key)
        redis_conn.expire(retry_key, 600)

        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou senha inválidos",
        )

    redis_conn.delete(retry_key)

    user_id_str = str(db_user.id)

    access_token = create_access_token(data={"sub": str(db_user.id), "type": "access"})
    refresh_token = create_refresh_token(data={"sub": str(db_user.id), "type": "refresh"})
    logger.info(f"LOGIN SUCESSO | Usuário: {db_user.username} ({user_data.email}) | IP: {ip}")

    response.set_cookie(
        key="access_token",
        value=f"Bearer {access_token}",
        httponly=True,
        max_age=1800,
        expires=1800,
        samesite="lax",
        secure=True,
    )

    return {"message": "Login realizado com sucesso"}

@router.post("/logout")
def logout(response: Response):
    response.delete_cookie(
        key="access_token",
        httponly=True,
        samesite="lax",
        secure=True
    )
    return {"message": "Logout realizado com sucesso"}