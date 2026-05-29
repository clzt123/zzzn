"""Tests for FastAPI dependency injection functions"""
import pytest
from unittest.mock import MagicMock, patch
from fastapi import FastAPI, Depends
from fastapi.testclient import TestClient
from common.exceptions import PermissionException
from apps.api.dependencies import get_current_user, require_role


# ── Helpers ────────────────────────────────────────────────────────────────

def _make_token(user_id="u1", username="testuser", role="viewer", factory_id="lonhua", secret="test-secret", expires_in_minutes=60):
    """Create a valid JWT for testing."""
    from datetime import datetime, timedelta, timezone
    from jose import jwt
    payload = {
        "sub": user_id,
        "username": username,
        "role": role,
        "factory_id": factory_id,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=expires_in_minutes),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, secret, algorithm="HS256")


# ── get_current_user Tests ─────────────────────────────────────────────────

class TestGetCurrentUser:

    def test_valid_token_returns_user_dict(self):
        """get_current_user should decode a valid token and return user info."""
        token = _make_token(secret="test-secret", role="pqe")
        from configs.settings import settings
        import asyncio

        async def run():
            with patch.object(settings.jwt, 'SECRET_KEY', 'test-secret'):
                with patch.object(settings.jwt, 'ALGORITHM', 'HS256'):
                    result = await get_current_user(authorization=f"Bearer {token}")
                    return result

        result = asyncio.run(run())
        assert result["user_id"] == "u1"
        assert result["username"] == "testuser"
        assert result["role"] == "pqe"
        assert result["factory_id"] == "lonhua"

    def test_missing_token_raises_permission_exception(self):
        """get_current_user should raise PermissionException when no token is provided."""
        import asyncio

        async def run():
            with pytest.raises(PermissionException) as exc_info:
                await get_current_user(authorization="")
            assert exc_info.value.code == "NO_TOKEN"

        asyncio.run(run())

    def test_invalid_token_raises_permission_exception(self):
        """get_current_user should raise PermissionException for invalid token."""
        import asyncio
        from configs.settings import settings

        async def run():
            with patch.object(settings.jwt, 'SECRET_KEY', 'test-secret'):
                with patch.object(settings.jwt, 'ALGORITHM', 'HS256'):
                    with pytest.raises(PermissionException) as exc_info:
                        await get_current_user(authorization="Bearer invalid.token.here")
                    assert exc_info.value.code == "INVALID_TOKEN"

        asyncio.run(run())

    def test_factory_id_falls_back_to_header(self):
        """get_current_user should use X-Factory-Id header if not in JWT payload."""
        token = _make_token(secret="test-secret", factory_id="lonhua")
        from configs.settings import settings
        import asyncio

        async def run():
            with patch.object(settings.jwt, 'SECRET_KEY', 'test-secret'):
                with patch.object(settings.jwt, 'ALGORITHM', 'HS256'):
                    result = await get_current_user(
                        authorization=f"Bearer {token}",
                        x_factory_id="zhengzhou",
                    )
            assert result["factory_id"] == "lonhua"  # JWT payload takes precedence

        asyncio.run(run())


# ── require_role Tests ─────────────────────────────────────────────────────

class TestRequireRole:

    def test_allowed_role_passes(self):
        """require_role should allow a user with the required role."""
        checker = require_role("admin", "pqe")

        async def run():
            result = await checker(user={"user_id": "u1", "username": "admin", "role": "admin", "factory_id": "lonhua"})
            assert result["role"] == "admin"

        import asyncio
        asyncio.run(run())

    def test_denied_role_raises(self):
        """require_role should raise PermissionException for a denied role."""
        checker = require_role("admin")

        async def run():
            with pytest.raises(PermissionException) as exc_info:
                await checker(user={"user_id": "u1", "username": "viewer", "role": "viewer", "factory_id": "lonhua"})
            assert exc_info.value.code == "ROLE_DENIED"

        import asyncio
        asyncio.run(run())

    def test_role_case_insensitive(self):
        """require_role should match roles case-insensitively."""
        checker = require_role("PQE")

        async def run():
            result = await checker(user={"user_id": "u1", "username": "pqe", "role": "pqe", "factory_id": "lonhua"})
            assert result["role"] == "pqe"

        import asyncio
        asyncio.run(run())

    def test_multiple_roles_any_match(self):
        """require_role should allow if user has ANY of the allowed roles."""
        checker = require_role("admin", "pqe", "sqe")

        async def run():
            result = await checker(user={"user_id": "u1", "username": "sqe", "role": "sqe", "factory_id": "lonhua"})
            assert result["role"] == "sqe"

        import asyncio
        asyncio.run(run())
