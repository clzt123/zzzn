"""tests/unit/conftest.py — Bridge @pytest.mark.asyncio to anyio backend"""
import pytest


def pytest_configure(config):
    config.addinivalue_line(
        "markers", "asyncio: mark test as async (proxied to anyio asyncio backend)"
    )


def pytest_collection_modifyitems(config, items):
    for item in items:
        if item.get_closest_marker("asyncio") and not item.get_closest_marker("anyio"):
            item.add_marker(pytest.mark.anyio)
