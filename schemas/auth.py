"""schemas/auth.py — authentication schemas (v1.0.0)"""
__version__ = "1.0.0"

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=3, max_length=100)
    password: str = Field(..., min_length=6)


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    expires_in: int


class UserProfile(BaseModel):
    id: str
    username: str
    full_name: str | None = None
    email: str | None = None
    role: str
    factory_id: str
