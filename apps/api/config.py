"""apps/api/config.py — API-specific configuration"""
from pydantic import BaseModel, Field
from configs.settings import settings


class APIConfig:
    """API-layer configuration aggregator.

    Reads from the global Settings singleton but can be extended with
    API-specific overrides.
    """
    APP_NAME: str = settings.APP_NAME
    APP_VERSION: str = settings.APP_VERSION
    DEBUG: bool = settings.DEBUG
    LOG_LEVEL: str = settings.LOG_LEVEL

    # JWT
    JWT_SECRET_KEY: str = settings.jwt.SECRET_KEY
    JWT_ALGORITHM: str = settings.jwt.ALGORITHM
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = settings.jwt.ACCESS_TOKEN_EXPIRE_MINUTES

    # CORS
    CORS_ALLOW_ORIGINS: list[str] = ["*"]
    CORS_ALLOW_CREDENTIALS: bool = True
    CORS_ALLOW_METHODS: list[str] = ["*"]
    CORS_ALLOW_HEADERS: list[str] = ["*"]

    # Rate limiting
    RATE_LIMIT_REQUESTS_PER_MINUTE: int = 60


api_config = APIConfig()
