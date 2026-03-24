import uuid
from fastapi import Depends, HTTPException, status, Request
from jose import jwt, JWTError
from sqlalchemy.orm import Session
from backend.app.core.config import settings
from backend.app.dependencies.database import get_db
from backend.app.models.user import User
from backend.app.core.logger import logger

def get_current_user(
        request: Request,
        db: Session = Depends(get_db)
):
    token = request.cookies.get("access_token")

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Não autenticado: Sessão ausente"
        )

    if token.startswith("Bearer "):
        token = token.replace("Bearer ", "")

    try:
        payload = jwt.decode(
            token,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM]
        )

        if payload.get("type") != "access":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Token de tipo inválido."
            )

        token_ua = payload.get("ua")
        current_ua = request.headers.get("user-agent", "Unknown")

        if token_ua and token_ua != current_ua:
            logger.warning(f"Divergência de User-Agent detectada! Token: {token_ua} | Atual: {current_ua}")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Contexto de acesso inválido. Segurança comprometida."
            )

        user_id_str: str = payload.get("sub")
        if user_id_str is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Identificador do usuário ausente no token"
            )

        try:
            user_id = uuid.UUID(user_id_str)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Formato de ID de usuário inválido"
            )

    except jwt.ExpiredSignatureError:
        logger.info(f"AUTH: Token expirado para o IP {request.client.host}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sessão expirada. Por favor, renove seu acesso."
        )

    except jwt.JWTError as e:
        logger.critical(f"SECURITY: Erro de assinatura JWT detectado! Erro: {str(e)} | IP: {request.client.host}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Erro na validação da assinatura digital"
        )

    user = db.query(User).filter(User.id == user_id).first()

    if not user:
        logger.error(f"AUTH: Token válido para usuário inexistente: {user_id}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuário inexistente ou desativado"
        )

    return user