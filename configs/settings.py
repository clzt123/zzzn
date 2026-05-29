"""configs/settings.py — Configuration management: ENV > secrets > .env > defaults"""
import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

ENV_FILE = os.environ.get("ENV_FILE", ".env")


class InfrastructureConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="INFRA__")
    POSTGRES_URL: str = Field(default="postgresql+asyncpg://postgres:postgres@localhost:5432/quality_copilot")
    NEO4J_URL: str = Field(default="bolt://localhost:7687")
    NEO4J_USER: str = Field(default="neo4j")
    NEO4J_PASSWORD: str = Field(default="password")
    MILVUS_HOST: str = Field(default="localhost")
    MILVUS_PORT: int = Field(default=19530)
    REDIS_URL: str = Field(default="redis://localhost:6379/0")


class ModelConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="MODEL__")
    DEEPSEEK_API_KEY: str = Field(default="")
    DEEPSEEK_BASE_URL: str = Field(default="https://api.deepseek.com")
    REASONING_MODEL: str = Field(default="deepseek-reasoner")
    FAST_MODEL: str = Field(default="deepseek-chat")
    EMBEDDING_MODEL: str = Field(default="BAAI/bge-m3")
    RERANKER_MODEL: str = Field(default="BAAI/bge-reranker-v2-m3")
    EMBEDDING_DEVICE: str = Field(default="cpu")
    LLM_MAX_CONCURRENCY: int = Field(default=10)
    LLM_TIMEOUT_SECONDS: int = Field(default=120)


class TenantConfig(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="TENANT__")
    FACTORY_IDS: list[str] = Field(default=["lonhua", "zhengzhou", "chengdu", "taiyuan"])
    DEFAULT_FACTORY_ID: str = Field(default="lonhua")


class FeatureFlags(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="FEATURE__")
    ENABLE_RCA_AGENT: bool = Field(default=True)
    ENABLE_RISK_AGENT: bool = Field(default=True)
    ENABLE_TRACE_AGENT: bool = Field(default=True)
    ENABLE_REPORT_AGENT: bool = Field(default=True)
    ENABLE_COPILOT_AGENT: bool = Field(default=True)
    ENABLE_STREAMING: bool = Field(default=True)
    ENABLE_ALERT_PUSH: bool = Field(default=False)
    ENABLE_COST_TRACKING: bool = Field(default=True)


class JWTSettings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="JWT__")
    SECRET_KEY: str = Field(default="change-me-in-production")
    ALGORITHM: str = Field(default="HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=60)
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7)


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,
        env_file_encoding="utf-8",
        extra="ignore",
    )
    infra: InfrastructureConfig = Field(default_factory=InfrastructureConfig)
    model: ModelConfig = Field(default_factory=ModelConfig)
    tenant: TenantConfig = Field(default_factory=TenantConfig)
    features: FeatureFlags = Field(default_factory=FeatureFlags)
    jwt: JWTSettings = Field(default_factory=JWTSettings)
    APP_NAME: str = Field(default="Quality AI Copilot")
    APP_VERSION: str = Field(default="0.1.0")
    DEBUG: bool = Field(default=False)
    LOG_LEVEL: str = Field(default="INFO")


settings = Settings()
