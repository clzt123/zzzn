#!/usr/bin/env python3
"""Export the FastAPI OpenAPI JSON spec to a file for Contract-First codegen.

Usage:
    python scripts/export_openapi.py                # outputs to stdout
    python scripts/export_openapi.py -o openapi.json  # write to file
    python scripts/export_openapi.py --pretty -o ../frontend/types/openapi.json

The frontend runs `npm run codegen` which calls tsx scripts/fetch-openapi.ts
to fetch from the running backend. This script is the offline alternative for
CI pipelines and local development without a running server.
"""
import argparse
import json
import sys
from pathlib import Path

# Ensure the project root is on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from apps.api.main import create_app  # noqa: E402


def main() -> None:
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
