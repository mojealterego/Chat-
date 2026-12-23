#!/usr/bin/env python3
"""Release gate for APK split batches.

Exit codes:
  0: every APK and the complete split batch pass
  1: review required (warnings only)
  2: one or more APKs are structurally invalid
  3: individual APKs pass, but the batch is incomplete or inconsistent
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

try:
    from .apkm_audit import audit_batch, render_markdown
except ImportError:
    from apkm_audit import audit_batch, render_markdown


def release_exit_code(report: dict[str, Any]) -> int:
    """Return a non-zero status for invalid files or invalid release sets."""
    summary = report.get("summary", {})
    if int(summary.get("files_error", 0)) > 0:
        return 2
    findings = report.get("group_findings", [])
    if any(item.get("level") == "ERROR" for item in findings):
        return 3
    if int(summary.get("files_warn", 0)) > 0 or any(
        item.get("level") == "WARN" for item in findings
    ):
        return 1
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apks", nargs="+", type=Path, help="APK files in one release batch")
    parser.add_argument("--json", dest="json_path", type=Path, help="Write JSON audit report")
    parser.add_argument("--markdown", dest="markdown_path", type=Path, help="Write Markdown audit report")
    args = parser.parse_args(argv)
    report = audit_batch(args.apks)
    payload = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.json_path:
        args.json_path.parent.mkdir(parents=True, exist_ok=True)
        args.json_path.write_text(payload, encoding="utf-8")
    if args.markdown_path:
        args.markdown_path.parent.mkdir(parents=True, exist_ok=True)
        args.markdown_path.write_text(render_markdown(report), encoding="utf-8")
    if not args.json_path and not args.markdown_path:
        print(payload, end="")
    return release_exit_code(report)


if __name__ == "__main__":
    raise SystemExit(main())
