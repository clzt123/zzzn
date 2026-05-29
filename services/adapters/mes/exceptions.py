"""adapters/mes/exceptions.py — MES-specific exception hierarchy (v1.0.0)"""


class MESAdapterError(Exception):
    """Base exception for all MES adapter failures."""

    def __init__(self, message: str, adapter_name: str = "", factory_id: str = ""):
        self.adapter_name = adapter_name
        self.factory_id = factory_id
        super().__init__(f"[{adapter_name}][{factory_id}] {message}")


class MESConnectionError(MESAdapterError):
    """Failed to connect to MES API (network, DNS, TLS)."""


class MESAuthenticationError(MESAdapterError):
    """MES authentication failed (expired token, invalid credentials)."""


class MESTimeoutError(MESAdapterError):
    """MES request exceeded timeout."""


class MESCircuitBreakerOpenError(MESAdapterError):
    """Circuit breaker is open — requests blocked to protect the system."""


class MESDataMappingError(MESAdapterError):
    """Failed to map MES raw data to DTO — schema mismatch or missing fields."""


class MESRateLimitError(MESAdapterError):
    """MES API rate limit exceeded."""


class MESValidationError(MESAdapterError):
    """MES returned data that fails validation against expected schema."""
