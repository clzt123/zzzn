"""services/auth_service.py — authentication and JWT token management"""
from datetime import datetime, timedelta, timezone
from jose import jwt
from configs.settings import settings


class AuthService:
    """认证服务，提供 JWT 访问令牌和刷新令牌的生成与解码。

    所有方法均为静态方法，使用配置中的密钥和算法进行 JWT 签名和验证。
    """

    @staticmethod
    def create_access_token(
        user_id: str, role: str, factory_id: str, username: str = ""
    ) -> str:
        """创建 JWT 访问令牌（Access Token）。

        Args:
            user_id: 用户标识符。
            role: 用户角色。
            factory_id: 工厂标识符。
            username: 用户名，为空时使用 user_id 代替。

        Returns:
            str: 编码后的 JWT 访问令牌字符串。
        """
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
        """创建 JWT 刷新令牌（Refresh Token），用于延长会话有效期。

        Args:
            user_id: 用户标识符。

        Returns:
            str: 编码后的 JWT 刷新令牌字符串。
        """
        payload = {
            "sub": user_id,
            "type": "refresh",
            "exp": datetime.now(timezone.utc) + timedelta(days=settings.jwt.REFRESH_TOKEN_EXPIRE_DAYS),
        }
        return jwt.encode(payload, settings.jwt.SECRET_KEY, algorithm=settings.jwt.ALGORITHM)

    @staticmethod
    def decode_token(token: str) -> dict:
        """解码并验证 JWT 令牌。

        Args:
            token: JWT 令牌字符串。

        Returns:
            dict: 解码后的令牌负载（payload）字典，包含 sub、role、factory_id 等字段。

        Raises:
            jose.exceptions.JWTError: 令牌无效、过期或签名不匹配时抛出。
        """
        return jwt.decode(token, settings.jwt.SECRET_KEY, algorithms=[settings.jwt.ALGORITHM])
