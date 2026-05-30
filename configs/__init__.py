"""configs 包 — 应用配置管理层

本包集中管理应用的所有配置项，遵循 ENV > secrets > .env > defaults 的优先级策略。
使用 pydantic-settings 实现类型安全的配置加载和环境变量绑定。

模块结构:
    - settings: 核心配置类，包含基础设施、模型、租户、功能开关和 JWT 等配置组。
"""