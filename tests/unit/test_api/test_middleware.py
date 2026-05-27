"""Tests for middleware components (auth, tracing, factory, audit, rate_limit)"""
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from common.middleware.auth import AuthMiddleware
from common.middleware.tracing import TracingMiddleware
from common.middleware.factory import FactoryMiddleware
from common.middleware.rate_limit import RateLimitMiddleware
from configs.settings import settings


def _make_token(user_id="u1", role="pqe", factory_id="lonhua", secret=None, expires_in_minutes=60):
    """Create a valid JWT for testing."""
    from datetime import datetime, timedelta, timezone
    from jose import jwt
    _secret = secret or settings.jwt.SECRET_KEY
    payload = {
        "sub": user_id,
        "username": user_id,
        "role": role,
        "factory_id": factory_id,
        "exp": datetime.now(timezone.utc) + timedelta(minutes=expires_in_minutes),
        "iat": datetime.now(timezone.utc),
    }
    return jwt.encode(payload, _secret, algorithm=settings.jwt.ALGORITHM)


def _make_app(*middleware_classes):
    """Build a minimal FastAPI app with specified middleware."""
    app = FastAPI()

    for mw_cls in middleware_classes:
        app.add_middleware(mw_cls)

    @app.get("/health")
    async def health():
        return {"status": "ok"}

    @app.get("/api/v1/test")
    async def protected():
        return {"message": "protected"}

    return app


# ── Auth Middleware Tests ───────────────────────────────────────────────────

class TestAuthMiddleware:

    def test_allows_health_endpoint(self):
        """AuthMiddleware should allow /health without a token."""
        app = _make_app(AuthMiddleware)
        client = TestClient(app)

        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

    def test_allows_docs_endpoint(self):
        """AuthMiddleware should allow /docs without a token."""
        app = _make_app(AuthMiddleware)
        client = TestClient(app)

        response = client.get("/docs")
        assert response.status_code == 200

    def test_allows_openapi_json(self):
        """AuthMiddleware should allow /openapi.json without a token."""
        app = _make_app(AuthMiddleware)
        client = TestClient(app)

        response = client.get("/openapi.json")
        assert response.status_code == 200

    def test_allows_login_endpoint(self):
        """AuthMiddleware should allow /api/v1/auth/login without a token."""
        app = _make_app(AuthMiddleware)
        client = TestClient(app)

        response = client.post("/api/v1/auth/login", json={"username": "x", "password": "testpass"})
        # Will return 400 (invalid credentials) not 401 (missing token)
        assert response.status_code != 401

    def test_blocks_unauthorized_request(self):
        """AuthMiddleware should return 401 for protected endpoints without token."""
        app = _make_app(AuthMiddleware)
        client = TestClient(app)

        response = client.get("/api/v1/test")
        assert response.status_code == 401
        body = response.json()
        assert body["error"]["code"] == "NO_TOKEN"

    def test_allows_valid_token(self):
        """AuthMiddleware should allow requests with a valid JWT token."""
        app = _make_app(AuthMiddleware)
        client = TestClient(app)

        token = _make_token()
        response = client.get("/api/v1/test", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 200
        assert response.json() == {"message": "protected"}

    def test_rejects_invalid_token(self):
        """AuthMiddleware should return 401 for an invalid token."""
        app = _make_app(AuthMiddleware)
        client = TestClient(app)

        response = client.get("/api/v1/test", headers={"Authorization": "Bearer invalid"})
        assert response.status_code == 401
        body = response.json()
        assert body["error"]["code"] == "INVALID_TOKEN"


# ── Tracing Middleware Tests ────────────────────────────────────────────────

class TestTracingMiddleware:

    def test_adds_trace_id_header(self):
        """TracingMiddleware should add X-Trace-Id to the response."""
        app = _make_app(TracingMiddleware)
        client = TestClient(app)

        response = client.get("/health")
        assert response.status_code == 200
        assert "X-Trace-Id" in response.headers
        # Should be a valid UUID
        import uuid
        trace_id = response.headers["X-Trace-Id"]
        try:
            uuid.UUID(trace_id)
        except ValueError:
            pytest.fail(f"X-Trace-Id '{trace_id}' is not a valid UUID")

    def test_propagates_existing_trace_id(self):
        """TracingMiddleware should propagate an existing X-Trace-Id header."""
        app = _make_app(TracingMiddleware)
        client = TestClient(app)

        response = client.get("/health", headers={"X-Trace-Id": "my-custom-trace-id"})
        assert response.headers["X-Trace-Id"] == "my-custom-trace-id"

    def test_traced_protected_endpoint(self):
        """TracingMiddleware should work for protected endpoints too."""
        app = _make_app(TracingMiddleware, AuthMiddleware)
        client = TestClient(app)

        token = _make_token()
        response = client.get(
            "/api/v1/test",
            headers={"Authorization": f"Bearer {token}"},
        )
        assert response.status_code == 200
        assert "X-Trace-Id" in response.headers


# ── Factory Middleware Tests ────────────────────────────────────────────────

class TestFactoryMiddleware:

    def test_allows_valid_factory_id(self):
        """FactoryMiddleware should allow a known factory_id."""
        app = _make_app(FactoryMiddleware)
        client = TestClient(app)

        response = client.get(
            "/api/v1/test",
            headers={"X-Factory-Id": "lonhua"},
        )
        assert response.status_code == 200

    def test_rejects_invalid_factory_id(self):
        """FactoryMiddleware should reject an unknown factory_id."""
        app = _make_app(FactoryMiddleware)
        client = TestClient(app)

        response = client.get(
            "/api/v1/test",
            headers={"X-Factory-Id": "unknown-factory"},
        )
        assert response.status_code == 400
        body = response.json()
        assert body["error"]["code"] == "INVALID_FACTORY"

    def test_defaults_factory_id_when_missing(self):
        """FactoryMiddleware should use default factory when header is missing."""
        app = _make_app(FactoryMiddleware)
        client = TestClient(app)

        response = client.get("/api/v1/test")
        assert response.status_code == 200

    def test_allows_public_paths_without_factory(self):
        """FactoryMiddleware should skip validation for public paths."""
        app = _make_app(FactoryMiddleware)
        client = TestClient(app)

        response = client.get("/health")
        assert response.status_code == 200


# ── Rate Limit Middleware Tests ─────────────────────────────────────────────

class TestRateLimitMiddleware:

    def test_allows_requests_within_limit(self):
        """RateLimitMiddleware should allow requests within the limit."""
        app = _make_app(RateLimitMiddleware)
        client = TestClient(app)

        for _ in range(3):
            response = client.get("/api/v1/test")
            assert response.status_code == 200

    def test_skips_non_api_paths(self):
        """RateLimitMiddleware should not rate-limit non-API paths."""
        app = _make_app(RateLimitMiddleware)
        client = TestClient(app)

        for _ in range(100):
            response = client.get("/health")
            assert response.status_code == 200

    def test_blocks_exceeding_requests(self):
        """RateLimitMiddleware should return 429 when limit is exceeded."""
        # Use a very low rate for testing
        from common.middleware.rate_limit import RateLimitMiddleware as RLM
        app = FastAPI()
        app.add_middleware(RLM, requests_per_minute=2)

        @app.get("/api/v1/test")
        async def test_endpoint():
            return {"ok": True}

        client = TestClient(app)

        # First 2 should succeed
        for _ in range(2):
            response = client.get("/api/v1/test")
            assert response.status_code == 200

        # 3rd should be rate limited
        response = client.get("/api/v1/test")
        assert response.status_code == 429
        body = response.json()
        assert body["error"]["code"] == "RATE_LIMITED"
