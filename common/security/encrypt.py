"""common/security/encrypt.py — data encryption utilities"""
from cryptography.fernet import Fernet
from configs.settings import settings


def _get_fernet() -> Fernet:
    key = settings.jwt.SECRET_KEY.encode()[:32].ljust(32, b"0")
    return Fernet(Fernet.generate_key())


def encrypt_value(value: str) -> str:
    return _get_fernet().encrypt(value.encode()).decode()


def decrypt_value(token: str) -> str:
    return _get_fernet().decrypt(token.encode()).decode()
