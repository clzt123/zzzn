"""configs/settings.py — 应用配置管理 (v0.1.0)

配置加载优先级: 环境变量 > secrets > .env 文件 > 代码默认值。

本模块使用 pydantic-settings 的 BaseSettings 实现类型安全的配置管理。
每个配置类通过 env_prefix 绑定对应的环境变量前缀，
例如 INFRA__ 前缀的变量会自动映射到 InfrastructureConfig 的对应字段。

配置组:
    - InfrastructureConfig: 基础设施连接配置（数据库、缓存、向量库）
    - ModelConfig: AI 模型配置（LLM、Embedding、Reranker）
    - TenantConfig: 多租户/多工厂配置
    - FeatureFlags: 功能开关
    - JWTSettings: JWT 认证配置
    - Settings: 顶层配置聚合类

全局单例:
    settings: 应用启动时自动加载的全局配置实例。
"""
import os
from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import Field

ENV_FILE = os.environ.get("ENV_FILE", ".env")


class InfrastructureConfig(BaseSettings):
    """基础设施连接配置。

    管理所有外部基础设施的连接参数，通过 INFRA__ 前缀的环境变量注入。

    属性:
        POSTGRES_URL: PostgreSQL 数据库连接 URL (asyncpg 驱动)。
        NEO4J_URL: Neo4j 图数据库连接 URL (bolt 协议)。
        NEO4J_USER: Neo4j 用户名。
        NEO4J_PASSWORD: Neo4j 密码。
        MILVUS_HOST: Milvus 向量数据库主机地址。
        MILVUS_PORT: Milvus 向量数据库端口，默认 19530。
        REDIS_URL: Redis 缓存连接 URL。
    """
    model_config = SettingsConfigDict(env_prefix="INFRA__")
    POSTGRES_URL: str = Field(default="postgresql+asyncpg://postgres:postgres@localhost:5432/quality_copilot")
    NEO4J_URL: str = Field(default="bolt://localhost:7687")
    NEO4J_USER: str = Field(default="neo4j")
    NEO4J_PASSWORD: str = Field(default="password")
    MILVUS_HOST: str = Field(default="localhost")
    MILVUS_PORT: int = Field(default=19530)
    REDIS_URL: str = Field(default="redis://localhost:6379/0")


class ModelConfig(BaseSettings):
    """AI 模型配置。

    管理所有 AI 模型的连接参数和运行配置，通过 MODEL__ 前缀的环境变量注入。

    属性:
        DEEPSEEK_API_KEY: DeepSeek API 密钥，生产环境应从 secrets 注入。
        DEEPSEEK_BASE_URL: DeepSeek API 基础 URL。
        REASONING_MODEL: 推理模型名称，用于复杂分析任务（如 RCA）。
        FAST_MODEL: 快速模型名称，用于简单对话和流式响应。
        EMBEDDING_MODEL: 文本 Embedding 模型名称，用于向量检索。
        RERANKER_MODEL: 重排序模型名称，用于检索结果精排。
        EMBEDDING_DEVICE: Embedding 模型运行设备，可选 "cpu" 或 "cuda"。
        LLM_MAX_CONCURRENCY: LLM 调用的最大并发数。
        LLM_TIMEOUT_SECONDS: LLM 调用的超时时间（秒）。
    """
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
    """多租户/多工厂配置。

    管理系统支持的所有工厂（租户）信息，通过 TENANT__ 前缀的环境变量注入。

    属性:
        FACTORY_IDS: 系统支持的工厂/厂区 ID 列表，
                     默认包含龙华、郑州、成都、太原。
        DEFAULT_FACTORY_ID: 默认工厂 ID，用于未指定工厂时的回退值。
    """
    model_config = SettingsConfigDict(env_prefix="TENANT__")
    FACTORY_IDS: list[str] = Field(default=["lonhua", "zhengzhou", "chengdu", "taiyuan"])
    DEFAULT_FACTORY_ID: str = Field(default="lonhua")


class FeatureFlags(BaseSettings):
    """功能开关配置。

    控制各业务模块的启用/禁用状态，通过 FEATURE__ 前缀的环境变量注入。
    所有开关默认启用（除告警推送外），可根据部署环境按需关闭。

    属性:
        ENABLE_RCA_AGENT: 是否启用根因分析 Agent，默认 True。
        ENABLE_RISK_AGENT: 是否启用风险评估 Agent，默认 True。
        ENABLE_TRACE_AGENT: 是否启用追溯 Agent，默认 True。
        ENABLE_REPORT_AGENT: 是否启用报告生成 Agent，默认 True。
        ENABLE_COPILOT_AGENT: 是否启用 Copilot 对话 Agent，默认 True。
        ENABLE_STREAMING: 是否启用 SSE 流式响应，默认 True。
        ENABLE_ALERT_PUSH: 是否启用告警推送，默认 False（需额外配置）。
        ENABLE_COST_TRACKING: 是否启用 LLM 调用成本追踪，默认 True。
    """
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
    """JWT 认证配置。

    管理 JSON Web Token 的生成和验证参数，通过 JWT__ 前缀的环境变量注入。
    生产环境必须覆盖默认密钥和过期时间。

    属性:
        SECRET_KEY: JWT 签名密钥，生产环境必须替换为安全随机字符串。
        ALGORITHM: JWT 签名算法，默认 HS256。
        ACCESS_TOKEN_EXPIRE_MINUTES: 访问令牌过期时间（分钟），默认 60 分钟。
        REFRESH_TOKEN_EXPIRE_DAYS: 刷新令牌过期时间（天），默认 7 天。
    """
    model_config = SettingsConfigDict(env_prefix="JWT__")
    SECRET_KEY: str = Field(default="change-me-in-production")
    ALGORITHM: str = Field(default="HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = Field(default=60)
    REFRESH_TOKEN_EXPIRE_DAYS: int = Field(default=7)


class Settings(BaseSettings):
    """顶层配置聚合类。

    聚合所有子配置组，并从 .env 文件加载环境变量。
    应用启动时通过此类的单例实例获取所有配置。

    配置加载源:
        - .env 文件（路径由 ENV_FILE 环境变量指定，默认 ".env"）
        - 系统环境变量（优先级高于 .env 文件）
        - 子配置类的环境变量前缀绑定

    属性:
        infra: 基础设施连接配置（数据库、缓存、向量库）。
        model: AI 模型配置（LLM、Embedding、Reranker）。
        tenant: 多工厂/租户配置。
        features: 功能开关配置。
        jwt: JWT 认证配置。
        APP_NAME: 应用名称，默认 "Quality AI Copilot"。
        APP_VERSION: 应用版本号，默认 "0.1.0"。
        DEBUG: 是否开启调试模式，默认 False。
        LOG_LEVEL: 日志级别，默认 "INFO"。

    配置规则:
        - extra="ignore": 忽略 .env 文件中未定义的额外字段
        - 子配置组通过 default_factory 延迟初始化，支持环境变量覆盖
    """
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


# 全局配置单例 —— 应用启动时自动加载，所有模块通过此实例获取配置
settings = Settings()
