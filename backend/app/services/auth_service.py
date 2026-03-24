import hashlib
from datetime import datetime, timedelta, timezone
from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from redis import Redis
from backend.app.core.security import verify_password, create_access_token, create_refresh_token, decode_token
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
            logger.warning(f"BRUTE FORCE BLOQUEADO | Email: {email} | IP: {ip}")
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Muitas tentativas. Tente novamente mais tarde."
            )

        db_user = self.db.query(User).filter(User.email == email).first()

        if not db_user or not verify_password(password, db_user.password):
            logger.warning(f"FALHA DE LOGIN | Email: {email} | IP: {ip} | UA: {ua}")
            self.redis.incr(retry_key)
            self.redis.expire(retry_key, 600)
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Email ou senha inválidos"
            )

        self.redis.delete(retry_key)

        access_token = create_access_token(data={"sub": str(db_user.id), "type": "access"})
        refresh_token = create_refresh_token(data={"sub": str(db_user.id), "type": "refresh"})

        self._register_session(db_user.id, refresh_token, ip, ua)

        logger.info(f"LOGIN SUCESSO | Usuário: {db_user.username} | IP: {ip}")
        return access_token, refresh_token

    def _register_session(self, user_id, refresh_token: str, ip: str, ua: str, commit: bool = True):
        token_hash = self._hash_token(refresh_token)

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
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Refresh token inválido ou expirado"
            )

        user_id = payload.get("sub")
        token_hash = self._hash_token(refresh_token_raw)

        session = self.db.query(UserSession).filter(
            UserSession.refresh_token == token_hash,
            UserSession.is_active == True
        ).first()

        if not session:
            logger.warning(f"TENTATIVA DE REUSO OU TOKEN REVOGADO | User: {user_id}")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Sessão inválida ou revogada"
            )

        new_access = create_access_token(data={"sub": str(user_id), "type": "access"})
        new_refresh = create_refresh_token(data={"sub": str(user_id), "type": "refresh"})

        session.is_active = False
        session.revoked_at = datetime.now(timezone.utc)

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
            logger.info(f"SESSÃO ENCERRADA | User: {session.user_id} | Session ID: {session.id}")