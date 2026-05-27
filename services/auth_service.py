"""services/auth_service.py — authentication and JWT token management"""
from datetime import datetime, timedelta, timezone
from jose import jwt
from configs.settings import settings


class AuthService:
    @staticmethod
    def create_access_token(
        user_id: str, role: str, factory_id: str, username: str = ""
    ) -> str:
        payload = {
            "sub": user_id,
            "username": username or user_id,
            "role": role,
            "factory_id": factory_id,
            "exp": datetime.now(timezone.utc) + timedelta(minutes=settings.jwt.ACCESS_TOKEN_EXPIRE_MINUTES),
            "iat": datetime.now(timezone.utc),
        }
        return jwt.encode(payload, settings.jwt.SECRET_KEY, algorithm=settings.jwt.ALGORITHM)

    @staticmethod
    def create_refresh_token(user_id: str) -> str:
        payload = {
            "sub": user_id,
            "type": "refresh",
            "exp": datetime.now(timezone.utc) + timedelta(days=settings.jwt.REFRESH_TOKEN_EXPIRE_DAYS),
        }
        return jwt.encode(payload, settings.jwt.SECRET_KEY, algorithm=settings.jwt.ALGORITHM)

    @staticmethod
    def decode_token(token: str) -> dict:
        return jwt.decode(token, settings.jwt.SECRET_KEY, algorithms=[settings.jwt.ALGORITHM])
