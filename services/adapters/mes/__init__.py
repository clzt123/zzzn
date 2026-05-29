"""adapters/mes â?Manufacturing Execution System adapter protocol (v1.0.0)

Defines a stable industrial protocol layer for MES integration.
All adapters (Foxconn, DISPATCH, mock) implement the same Protocol.

Design principles:
- Protocol/ABC-based dispatch â?never if/else on mes_type
- All returns are Typed Schemas â?never dict[str, Any]
- MES DTO â?Adapter Mapping â?Domain Entity translation layer
- Every adapter: timeout, retry, circuit breaker, trace_id, factory_id
"""
__version__ = "1.0.0"

from services.adapters.mes.protocol import MESAdapter
from services.adapters.mes.registry import MESAdapterRegistry

__all__ = ["MESAdapter", "MESAdapterRegistry", "__version__"]
