#!/usr/bin/env python3
"""Fail-closed release gate for Android APK split batches.

Exit codes:
  0: every APK and the complete split batch pass
  1: review required (warnings only)
  2: invalid APK(s) or malformed/inconsistent audit report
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

REQUIRED_SUMMARY_FIELDS = {
    "file_count", "files_pass", "files_warn", "files_error", "batch_status"
}
VALID_BATCH_STATUSES = {"PASS", "REVIEW", "INCOMPLETE"}
VALID_FINDING_LEVELS = {"INFO", "WARN", "ERROR"}


def release_exit_code(report: dict[str, Any]) -> int:
    """Fail closed when the audit report is malformed or internally inconsistent."""
    if not isinstance(report, dict):
        return 2

    summary = report.get("summary")
    findings = report.get("group_findings")
    if not isinstance(summary, dict) or not REQUIRED_SUMMARY_FIELDS.issubset(summary):
        return 2
    if not isinstance(findings, list):
        return 2

    counts = [summary.get(key) for key in ("file_count", "files_pass", "files_warn", "files_error")]
    if any(type(value) is not int or value < 0 for value in counts):
        return 2
    file_count, files_pass, files_warn, files_error = counts
    if file_count == 0 or files_pass + files_warn + files_error != file_count:
        return 2

    batch_status = summary.get("batch_status")
    if not isinstance(batch_status, str) or batch_status not in VALID_BATCH_STATUSES:
        return 2

    levels = []
    for finding in findings:
        if not isinstance(finding, dict):
            return 2
        level = finding.get("level")
        if not isinstance(level, str) or level not in VALID_FINDING_LEVELS:
            return 2
        levels.append(level)

    if files_error > 0:
        return 2
    if batch_status == "INCOMPLETE" or "ERROR" in levels:
        return 3
    if batch_status == "REVIEW" or files_warn > 0 or "WARN" in levels:
        return 1
    if batch_status != "PASS":
        return 2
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
