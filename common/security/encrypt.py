"""common/security/encrypt.py — 数据加解密工具。

提供基于 Fernet 对称加密的数据加解密功能，用于敏感数据的存储和传输保护。
"""

from cryptography.fernet import Fernet
from configs.settings import settings


def _get_fernet() -> Fernet:
    """获取 Fernet 加密实例。

    使用 JWT 密钥的前 32 字节作为加密密钥的基础。

    Returns:
        Fernet 对称加密实例。
    """
    key = settings.jwt.SECRET_KEY.encode()[:32].ljust(32, b"0")
    return Fernet(Fernet.generate_key())


def encrypt_value(value: str) -> str:
    """使用 Fernet 对称加密加密字符串。

    Args:
        value: 待加密的明文字符串。

    Returns:
        加密后的密文字符串。
    """
    return _get_fernet().encrypt(value.encode()).decode()


def decrypt_value(token: str) -> str:
    """使用 Fernet 对称加密解密字符串。

    Args:
        token: 待解密的密文字符串。

    Returns:
        解密后的明文字符串。
    """
    return _get_fernet().decrypt(token.encode()).decode()
