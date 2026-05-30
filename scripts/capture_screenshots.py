"""前端页面截图捕获脚本。

通过 Playwright 无头浏览器自动截取 Quality AI Copilot 前端各页面的截图，
用于文档、演示和测试记录。

截图页面:
    - dashboard: 仪表盘主页 (/dashboard)
    - rca-graph: 根因分析页面 (/rca)
    - copilot-chat: AI Copilot 对话页面 (/copilot)
    - evaluation: 报告评估页面 (/report)

输出目录: docs/screenshots/

使用方法:
    1. 启动后端:  python -m apps.api.main
    2. 启动前端:  cd frontend && npm run dev
    3. 运行脚本:  python scripts/capture_screenshots.py

环境变量:
    BASE_URL: 前端地址，默认 http://localhost:3000

依赖:
    pip install playwright
    playwright install chromium
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


def capture_with_playwright():
    """使用 Playwright 无头浏览器捕获前端各页面的截图。

    使用 Chromium 无头模式，以 2x 设备像素比 (Retina) 截取 1440x900 视口的页面。
    每个页面等待网络空闲后额外等待 1 秒以确保内容渲染完毕。

    截取的页面:
        - /dashboard -> dashboard.png
        - /rca -> rca-graph.png
        - /copilot -> copilot-chat.png
        - /report -> evaluation.png

    输出路径: {project_root}/docs/screenshots/

    错误处理:
        单个页面截图失败时会打印 SKIP 信息，不会中断其他页面的截图。

    注意:
        - 需要 Playwright 和 Chromium 已安装
        - 需要前端服务在 BASE_URL 上运行
        - 使用 --no-sandbox 参数以兼容 Docker 环境
    """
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
