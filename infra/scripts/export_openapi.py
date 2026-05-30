#!/usr/bin/env python3
"""OpenAPI 规范导出工具 — 将 FastAPI 的 OpenAPI JSON Schema 导出为文件。

支持 Contract-First 开发模式，无需启动服务器即可生成 OpenAPI 规范文件，
供前端 TypeScript 代码生成器使用。

使用场景:
    - CI/CD 流水线中的离线代码生成
    - 本地开发无需启动服务器即可生成前端类型定义
    - API 文档生成和版本管理

使用方法:
    python scripts/export_openapi.py                     # 输出到 stdout
    python scripts/export_openapi.py -o openapi.json     # 写入文件
    python scripts/export_openapi.py --pretty -o ../frontend/types/openapi.json  # 格式化输出
    python scripts/export_openapi.py --frontend          # 快捷写入前端目录

前端集成:
    在线模式: cd frontend && npm run codegen (通过 tsx scripts/fetch-openapi.ts 从运行中的后端获取)
    离线模式: 使用本脚本生成 openapi.json 备用
"""
import argparse
import json
import sys
from pathlib import Path

# Ensure the project root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from apps.api.main import create_app  # noqa: E402


def main() -> None:
    """OpenAPI 规范导出的主函数。

    解析命令行参数，创建 FastAPI 应用实例，调用 app.openapi() 生成 OpenAPI schema，
    然后根据参数将 JSON 输出到文件或 stdout。

    命令行参数:
        -o, --output: 输出文件路径（默认输出到 stdout）
        --pretty: 是否格式化 JSON 输出（缩进2空格）
        --frontend: 快捷模式，直接输出到 ../frontend/types/openapi.json

    处理流程:
        1. 解析命令行参数
        2. 创建 FastAPI 应用实例 (create_app)
        3. 调用 app.openapi() 生成完整 schema
        4. 序列化为 JSON（可选格式化）
        5. 写入文件或打印到 stdout
    """
    parser = argparse.ArgumentParser(
        description="Export FastAPI OpenAPI spec to JSON"
    )
    parser.add_argument(
        "-o", "--output",
        type=Path,
        help="Output file path (default: stdout)",
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        help="Pretty-print JSON output",
    )
    parser.add_argument(
        "--frontend",
        action="store_true",
        help="Shortcut: write to ../frontend/types/openapi.json",
    )
    args = parser.parse_args()

    app = create_app()
    schema = app.openapi()

    indent = 2 if args.pretty else None
    json_str = json.dumps(schema, indent=indent, ensure_ascii=False)

    output_path = args.output
    if args.frontend:
        output_path = (
            Path(__file__).resolve().parent.parent
            / "frontend"
            / "types"
            / "openapi.json"
        )

    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json_str, encoding="utf-8")
        print(f"OpenAPI spec written to {output_path} "
              f"({len(json_str)} bytes)")
    else:
        print(json_str)


if __name__ == "__main__":
    main()
