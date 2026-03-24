import hashlib
import uuid
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from redis import Redis

from backend.app.core.security import (
    verify_password,
    create_access_token,
    create_refresh_token,
    decode_token
)
from backend.app.models.user import User
from backend.app.models.user_session import UserSession
from backend.app.core.logger import logger

class AuthService:
    def __init__(self, db: Session, redis: Redis):
        self.db = db
        self.redis = redis

    def _hash_token(self, token: str) -> str:
        return hashlib.sha256(token.encode()).hexdigest()

    def authenticate_user(self, email: str, password: str, ip: str, ua: str):
        retry_key = f"login_retries:{email}"
        retries = self.redis.get(retry_key)

        if retries and int(retries) >= 5:
            logger.warning(f"SECURITY: Brute Force bloqueado | Email: {email} | IP: {ip}")
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Muitas tentativas. Sua conta está temporariamente bloqueada."
            )

        db_user = self.db.query(User).filter(User.email == email).first()

        if not db_user or not verify_password(password, db_user.password):
            logger.warning(f"AUTH: Falha de login | Email: {email} | IP: {ip}")
            self.redis.incr(retry_key)
            self.redis.expire(retry_key, 600)  # Bloqueio de 10 minutos
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Credenciais inválidas"
            )

        self.redis.delete(retry_key)

        access_token = create_access_token(data={
            "sub": str(db_user.id),
            "type": "access",
            "ua": ua
        })
        refresh_token = create_refresh_token(data={
            "sub": str(db_user.id),
            "type": "refresh"
        })

        self._register_session(db_user.id, refresh_token, ip, ua)

        logger.info(f"AUTH: Login realizado | Usuário: {db_user.email} | IP: {ip}")
        return access_token, refresh_token

    def _register_session(self, user_id, refresh_token_raw: str, ip: str, ua: str, commit: bool = True):
        token_hash = self._hash_token(refresh_token_raw)

        new_session = UserSession(
            user_id=user_id,
            refresh_token=token_hash,
            ip_address=ip,
            user_agent=ua,
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
            is_active=True
        )
        self.db.add(new_session)
        if commit:
            self.db.commit()

    def refresh_session(self, refresh_token_raw: str, ip: str, ua: str):
        payload = decode_token(refresh_token_raw)
        if not payload or payload.get("type") != "refresh":
            raise HTTPException(status_code=401, detail="Token inválido")

        user_id = payload.get("sub")
        token_hash = self._hash_token(refresh_token_raw)

        session = self.db.query(UserSession).filter(
            UserSession.refresh_token == token_hash
        ).first()

        if not session or not session.is_active:
            logger.critical(f"SECURITY: Tentativa de REUSO de token! User: {user_id}. Revogando acesso global.")
            self.db.query(UserSession).filter(UserSession.user_id == user_id).update({"is_active": False})
            self.db.commit()
            raise HTTPException(status_code=401, detail="Sessão comprometida. Faça login novamente.")

        if session.user_agent != ua:
            logger.warning(f"SECURITY: Session Hijacking detectado! Original: {session.user_agent} | Atual: {ua}")
            session.is_active = False
            self.db.commit()
            raise HTTPException(status_code=403, detail="Contexto de acesso alterado.")

        session.is_active = False
        session.revoked_at = datetime.now(timezone.utc)

        new_access = create_access_token(data={"sub": str(user_id), "type": "access", "ua": ua})
        new_refresh = create_refresh_token(data={"sub": str(user_id), "type": "refresh"})

        self._register_session(user_id, new_refresh, ip, ua, commit=False)
        self.db.commit()

        return new_access, new_refresh

    def logout(self, refresh_token_raw: str):
        if not refresh_token_raw:
            return

        token_hash = self._hash_token(refresh_token_raw)
        session = self.db.query(UserSession).filter(
            UserSession.refresh_token == token_hash,
            UserSession.is_active == True
        ).first()

        if session:
            session.is_active = False
            session.revoked_at = datetime.now(timezone.utc)
            self.db.commit()
            logger.info(f"AUTH: Logout realizado | User: {session.user_id}")