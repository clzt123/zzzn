"""Capture screenshots of the running Quality AI Copilot frontend.

Usage:
    1. Start the backend:  python -m apps.api.main
    2. Start the frontend: cd frontend && npm run dev
    3. Run this script:    python scripts/capture_screenshots.py

Requires:
    pip install playwright
    playwright install chromium

Usage:
    1. Start backend:  python -m apps.api.main
    2. Start frontend: cd frontend && npm run dev
    3. Run this script: python scripts/capture_screenshots.py
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def capture_with_playwright():
    from playwright.sync_api import sync_playwright

    base_url = os.environ.get("BASE_URL", "http://localhost:3000")
    output_dir = Path(__file__).resolve().parent.parent / "docs" / "screenshots"
    output_dir.mkdir(parents=True, exist_ok=True)

    pages = {
        "dashboard": "/dashboard",
        "rca-graph": "/rca",
        "copilot-chat": "/copilot",
        "evaluation": "/report",
    }

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--no-sandbox"])
        context = browser.new_context(
            viewport={"width": 1440, "height": 900},
            device_scale_factor=2,
        )
        page = context.new_page()

        for name, path in pages.items():
            try:
                page.goto(f"{base_url}{path}", wait_until="networkidle", timeout=15000)
                page.wait_for_timeout(1000)
                output_path = output_dir / f"{name}.png"
                page.screenshot(path=str(output_path), full_page=False)
                print(f"  OK: {output_path.name}")
            except Exception as exc:
                print(f"  SKIP: {name} - {exc}")

        browser.close()


if __name__ == "__main__":
    print("Capturing screenshots...")
    try:
        capture_with_playwright()
        print("Done.")
    except Exception as e:
        print(f"Error: {e}")
        print("Make sure you have installed: pip install playwright && playwright install chromium")
        sys.exit(1)
