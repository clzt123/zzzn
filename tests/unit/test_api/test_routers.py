"""Tests for API Router endpoints using FastAPI TestClient"""
import pytest
from unittest.mock import MagicMock, AsyncMock, patch
from fastapi.testclient import TestClient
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


def _make_mock_rca_service():
    """Create a mock RCAApplicationService that returns canned data."""
    mock = MagicMock()
    mock.analyze = AsyncMock(return_value=type(
        "MockRCAResponse", (), {
            "root_causes": [],
            "confidence": 0.5,
            "similar_cases": [],
            "recommended_capa": [],
            "risk_level": "low",
            "requires_human_review": False,
            "analysis_id": "mock-id",
            "model_used": "test",
            "citations": [],
        }
    )())
    mock.get_history = AsyncMock(return_value={"items": [], "total": 0})
    return mock


def _make_mock_risk_service():
    """Create a mock RiskApplicationService."""
    mock = MagicMock()
    mock.assess = AsyncMock(return_value=type(
        "MockRiskResponse", (), {
            "active_alerts": [],
            "risk_summary": {},
            "cpk_trend": [],
        }
    )())
    return mock


def _make_mock_trace_service():
    """Create a mock TraceApplicationService."""
    mock = MagicMock()
    mock.trace = AsyncMock(return_value=type(
        "MockTraceResponse", (), {
            "impacted_products": [],
            "impacted_customers": [],
            "impacted_work_orders": [],
            "shipped_quantity": 0,
            "quarantine_recommendation": "",
            "trace_id": "mock-trace",
        }
    )())
    return mock


def _make_mock_report_service():
    """Create a mock ReportApplicationService."""
    mock = MagicMock()
    mock.generate = AsyncMock(return_value=type(
        "MockReportResponse", (), {
            "report_id": "mock-report",
            "report_type": "8d",
            "markdown_content": "",
            "pdf_url": None,
            "docx_url": None,
            "generated_at": "",
        }
    )())
    return mock


def _make_mock_copilot_service():
    """Create a mock CopilotApplicationService."""
    mock = MagicMock()
    mock.chat = AsyncMock(return_value=type(
        "MockCopilotResponse", (), {
            "message": "mock response",
            "intent": None,
            "citations": [],
            "sql_rendered": None,
            "cypher_rendered": None,
            "conversation_id": "mock-conv",
        }
    )())
    return mock


def _create_test_client_with_mocks():
    """Create a TestClient backed by a fresh app with all services mocked.

    Strategy:
    1. Clear sys.modules for apps.api.* to ensure fresh imports.
    2. Create the app (imports all modules with fresh _service_registry).
    3. Pre-populate the LIVE _service_registry with mock services.
    4. Return TestClient.
    """
    import sys
    import apps.api.dependencies as deps

    # Step 1: Clear cached modules
    modules_to_clear = [k for k in list(sys.modules.keys()) if k.startswith("apps.api")]
    for m in modules_to_clear:
        del sys.modules[m]
    # Also clear deps itself to get a truly fresh _service_registry
    if "apps.api.dependencies" in sys.modules:
        del sys.modules["apps.api.dependencies"]

    # Step 2: Create app (triggers fresh imports)
    from apps.api.main import create_app
    app = create_app()

    # Step 3: Now populate the LIVE service registry with mocks
    # Re-import deps to get the same module the routers are using
    import apps.api.dependencies as live_deps
    live_deps._service_registry.clear()
    live_deps._service_registry["rca"] = _make_mock_rca_service()
    live_deps._service_registry["risk"] = _make_mock_risk_service()
    live_deps._service_registry["trace"] = _make_mock_trace_service()
    live_deps._service_registry["report"] = _make_mock_report_service()
    live_deps._service_registry["copilot"] = _make_mock_copilot_service()

    return TestClient(app)


# ── Fixtures ───────────────────────────────────────────────────────────────

@pytest.fixture
def auth_headers():
    """Create authorization headers with a valid JWT (pqe role)."""
    token = _make_token(role="pqe")
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers():
    """Create authorization headers for an admin user."""
    token = _make_token(role="admin")
    return {"Authorization": f"Bearer {token}"}


# ── Health Endpoint Tests ───────────────────────────────────────────────────

class TestHealthEndpoint:

    def test_health_endpoint(self):
        """Test the /health endpoint returns ok."""
        client = _create_test_client_with_mocks()
        response = client.get("/health")
        assert response.status_code == 200
        body = response.json()
        assert body["status"] == "ok"
        assert "version" in body


# ── Auth Router Tests ───────────────────────────────────────────────────────

class TestAuthRouter:

    def test_login_valid_credentials(self):
        """Test login with valid credentials returns tokens."""
        client = _create_test_client_with_mocks()

        response = client.post(
            "/api/v1/auth/login",
            json={"username": "admin", "password": "admin123"},
        )
        assert response.status_code == 200
        body = response.json()
        assert "access_token" in body
        assert "refresh_token" in body
        assert body["token_type"] == "bearer"

    def test_login_invalid_credentials(self):
        """Test login with invalid credentials returns error."""
        client = _create_test_client_with_mocks()

        response = client.post(
            "/api/v1/auth/login",
            json={"username": "wrong", "password": "wrongpass"},
        )
        assert response.status_code == 400
        body = response.json()
        assert body["error"]["code"] == "LOGIN_FAILED"

    def test_me_requires_auth(self):
        """Test /me endpoint returns 401 without auth."""
        client = _create_test_client_with_mocks()

        response = client.get("/api/v1/auth/me")
        assert response.status_code == 401

    def test_me_with_valid_token(self, auth_headers):
        """Test /me endpoint returns user profile with valid token."""
        client = _create_test_client_with_mocks()

        response = client.get("/api/v1/auth/me", headers=auth_headers)
        assert response.status_code == 200
        body = response.json()
        assert body["id"] == "u1"
        assert body["role"] == "pqe"


# ── RCA Router Tests ────────────────────────────────────────────────────────

class TestRCARouter:

    def test_analyze_requires_auth(self):
        """Test /rca/analyze returns 401 without auth."""
        client = _create_test_client_with_mocks()

        response = client.post(
            "/api/v1/rca/analyze",
            json={"defect_code": "D-001", "symptom": "Test symptom for analysis"},
        )
        assert response.status_code == 401

    def test_analyze_with_auth(self, auth_headers):
        """Test /rca/analyze works with valid auth (mocked service)."""
        client = _create_test_client_with_mocks()

        response = client.post(
            "/api/v1/rca/analyze",
            json={"defect_code": "D-001", "symptom": "Test symptom for analysis"},
            headers=auth_headers,
        )
        assert response.status_code == 200

    def test_analyze_requires_role(self, auth_headers):
        """Test /rca/analyze denies access for viewer role."""
        viewer_token = _make_token(role="viewer")
        viewer_headers = {"Authorization": f"Bearer {viewer_token}"}

        client = _create_test_client_with_mocks()

        response = client.post(
            "/api/v1/rca/analyze",
            json={"defect_code": "D-001", "symptom": "Test symptom for analysis"},
            headers=viewer_headers,
        )
        assert response.status_code == 400
        assert "ROLE_DENIED" in str(response.json())

    def test_history_endpoint(self, auth_headers):
        """Test /rca/history returns placeholder data."""
        client = _create_test_client_with_mocks()

        response = client.get("/api/v1/rca/history", headers=auth_headers)
        assert response.status_code == 200


# ── Protected Endpoint Tests ────────────────────────────────────────────────

class TestProtectedEndpoints:

    def test_all_protected_endpoints_require_auth(self):
        """Test that all API endpoints return 401 without auth."""
        client = _create_test_client_with_mocks()

        endpoints = [
            ("POST", "/api/v1/rca/analyze", {"defect_code": "D-001", "symptom": "Valid test symptom"}),
            ("GET", "/api/v1/risk/assess", None),
        ]
        for method, path, body in endpoints:
            if method == "POST":
                resp = client.post(path, json=body or {})
            else:
                resp = client.get(path)
            assert resp.status_code in (401, 422), f"{method} {path} should require auth"

    def test_public_endpoints_no_auth(self):
        """Test that public endpoints work without auth."""
        client = _create_test_client_with_mocks()

        public = ["/health", "/docs", "/openapi.json"]
        for path in public:
            resp = client.get(path)
            assert resp.status_code == 200, f"{path} should be public"


# ── Rate Limit + Auth Combined Test ─────────────────────────────────────────

class TestRateLimitHeader:

    def test_protected_endpoint_with_admin(self, admin_headers):
        """Test that admin can access RCA analyze."""
        client = _create_test_client_with_mocks()

        response = client.post(
            "/api/v1/rca/analyze",
            json={"defect_code": "D-001", "symptom": "Admin test symptom"},
            headers=admin_headers,
        )
        assert response.status_code == 200
