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
    from .apk_stamp_sidecars import write_report, write_report_text
except ImportError:
    from apkm_audit import audit_batch, render_markdown
    from apk_stamp_sidecars import write_report, write_report_text

REQUIRED_SUMMARY_FIELDS = {
    "file_count", "files_pass", "files_warn", "files_error", "batch_status"
}
VALID_BATCH_STATUSES = {"PASS", "REVIEW", "INCOMPLETE"}
VALID_FINDING_LEVELS = {"INFO", "WARN", "ERROR"}


def release_exit_code(report: dict[str, Any]) -> int:
    """Fail closed on malformed reports, count drift and contradictory per-file evidence."""
    if not isinstance(report, dict) or type(report.get("schema_version")) is not int:
        return 2
    if report["schema_version"] != 1:
        return 2

    summary = report.get("summary")
    findings = report.get("group_findings")
    files = report.get("files")
    if not isinstance(summary, dict) or not REQUIRED_SUMMARY_FIELDS.issubset(summary):
        return 2
    if not isinstance(findings, list) or not isinstance(files, list):
        return 2

    counts = [summary.get(key) for key in ("file_count", "files_pass", "files_warn", "files_error")]
    if any(type(value) is not int or value < 0 for value in counts):
        return 2
    file_count, files_pass, files_warn, files_error = counts
    if file_count == 0 or len(files) != file_count:
        return 2

    batch_status = summary.get("batch_status")
    if not isinstance(batch_status, str) or batch_status not in VALID_BATCH_STATUSES:
        return 2

    calculated = {"PASS": 0, "WARN": 0, "ERROR": 0}
    seen_names: set[str] = set()
    for item in files:
        if not isinstance(item, dict):
            return 2
        status = item.get("status")
        filename = item.get("filename")
        item_findings = item.get("findings")
        if not isinstance(status, str) or status not in calculated:
            return 2
        if not isinstance(filename, str) or not filename:
            return 2
        folded = filename.casefold()
        if folded in seen_names:
            return 2
        seen_names.add(folded)
        if not isinstance(item_findings, list):
            return 2
        levels = []
        for finding in item_findings:
            if not isinstance(finding, dict):
                return 2
            level = finding.get("level")
            if not isinstance(level, str) or level not in VALID_FINDING_LEVELS:
                return 2
            levels.append(level)
        if "ERROR" in levels and status != "ERROR":
            return 2
        if "ERROR" not in levels and "WARN" in levels and status != "WARN":
            return 2
        if not any(level in {"ERROR", "WARN"} for level in levels) and status != "PASS":
            return 2
        calculated[status] += 1

    if calculated != {"PASS": files_pass, "WARN": files_warn, "ERROR": files_error}:
        return 2

    group_levels = []
    for finding in findings:
        if not isinstance(finding, dict):
            return 2
        level = finding.get("level")
        code = finding.get("code")
        message = finding.get("message")
        if not isinstance(level, str) or level not in VALID_FINDING_LEVELS:
            return 2
        if not isinstance(code, str) or not isinstance(message, str):
            return 2
        group_levels.append(level)

    if files_error > 0:
        return 2
    if batch_status == "INCOMPLETE" or "ERROR" in group_levels:
        return 3
    if batch_status == "REVIEW" or files_warn > 0 or "WARN" in group_levels:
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
    payload = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"

    try:
        if args.json_path:
            write_report(args.json_path, report)
        if args.markdown_path:
            write_report_text(args.markdown_path, render_markdown(report))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"REPORT WRITE ERROR: {exc}\n")
    if not args.json_path and not args.markdown_path:
        print(payload, end="")
    return release_exit_code(report)


if __name__ == "__main__":
    raise SystemExit(main())
