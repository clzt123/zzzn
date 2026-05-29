"""adapters/mes/dispatch â?DISPATCH MES adapter (v1.0.0)

DISPATCH MES API integration (alternate MES vendor).
Replace NotImplementedError with actual API calls.
"""
from services.adapters.mes.dispatch.adapter import DispatchMESAdapter

__all__ = ["DispatchMESAdapter"]
