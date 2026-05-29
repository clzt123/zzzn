"""Auth API Router — thin request/response layer"""
from fastapi import APIRouter, Depends
from configs.settings import settings
from schemas.auth import LoginRequest, TokenResponse, UserProfile
from common.exceptions import PermissionException
from apps.api.dependencies import get_current_user

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(request: LoginRequest):
    """Authenticate user and return JWT tokens.

    In production, this validates credentials against a user database.
    For now, uses mock credentials for development.
    """
    # Mock credential check — replace with real DB auth in production
    if request.username == "admin" and request.password == "admin123":
        from services.auth_service import AuthService
        auth = AuthService()
        access_token = auth.create_access_token(
            user_id="u1", username="admin", role="admin", factory_id="lonhua"
        )
        refresh_token = auth.create_refresh_token(user_id="u1")
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=settings.jwt.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        )
    raise PermissionException(code="LOGIN_FAILED", message="Invalid credentials")


@router.get("/me", response_model=UserProfile)
async def get_profile(user: dict = Depends(get_current_user)):
    """Return the current authenticated user's profile."""
    return UserProfile(
        id=user["user_id"],
        username=user["username"],
        role=user["role"],
        factory_id=user["factory_id"],
    )
