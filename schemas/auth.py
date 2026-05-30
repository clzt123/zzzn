"""schemas/auth.py — 用户认证与授权数据模型 (v1.0.0)

本模块定义与用户认证 (Authentication) 和用户信息相关的 Pydantic 模型，包括:
    - LoginRequest: 登录请求，验证用户名和密码
    - TokenResponse: JWT 令牌响应，包含访问令牌和刷新令牌
    - UserProfile: 用户个人资料信息

所有认证相关接口均使用本模块定义的 Schema 进行请求验证和响应序列化。
"""
__version__ = "1.0.0"

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """登录请求模型。

    用于用户通过用户名和密码进行身份认证的请求体。

    属性:
        username: 用户名，长度 3-100 字符。
        password: 密码，长度至少 6 字符。

    验证规则:
        - username 长度在 3-100 字符之间
        - password 长度至少 6 字符
    """
    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=6)


class TokenResponse(BaseModel):
    """JWT 令牌响应模型。

    用户登录成功后返回的认证令牌信息，包含短期访问令牌和长期刷新令牌。

    属性:
        access_token: JWT 访问令牌，用于 API 请求认证。
        refresh_token: JWT 刷新令牌，用于获取新的访问令牌。
        token_type: 令牌类型，固定为 "bearer"。
        expires_in: 访问令牌的有效时长（秒）。
    """
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class UserProfile(BaseModel):
    """用户个人资料模型。

    包含当前登录用户的基本身份信息和所属工厂。

    属性:
        id: 用户唯一标识符。
        username: 用户名。
        full_name: 用户全名，可选。
        email: 用户邮箱地址，可选。
        role: 用户角色，如 "admin"、"engineer"、"operator"、"supervisor"。
        factory_id: 用户所属工厂标识符。
    """
    id: str
    username: str
    full_name: str | None = None
    email: str | None = None
    role: str
    factory_id: str
