"""Safe, read-only import boundary for OpenHack source-scan findings.

Proof-of-concept scripts, commands, provider data and execution fields are deliberately
not imported. All source strings remain untrusted display data.
"""
from __future__ import annotations
import json
import re
from pathlib import PurePosixPath

MAX_REPORT_BYTES = 20 * 1024 * 1024
MAX_FINDINGS = 5000
SEVERITIES = {"critical", "high", "medium", "low"}
VALIDATIONS = {"pending", "validated", "rejected", "uncertain"}
CWE_PATTERN = re.compile(r"^CWE-[0-9]{1,6}$")
CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")

class FindingImportError(ValueError):
    pass

def _text(value, field, limit, required=True):
    if not isinstance(value, str):
        raise FindingImportError(f"{field} must be a string")
    value = value.strip()
    if required and not value:
        raise FindingImportError(f"{field} must not be empty")
    if len(value) > limit:
        raise FindingImportError(f"{field} exceeds {limit} characters")
    if CONTROL_CHARS.search(value):
        raise FindingImportError(f"{field} contains control characters")
    return value

def _relative_source_path(value):
    value = _text(value, "file", 500)
    if "\\" in value or "\x00" in value or ":" in value:
        raise FindingImportError("Finding file path is not a safe relative POSIX path")
    path = PurePosixPath(value)
    parts = value.split("/")
    if path.is_absolute() or any(part in ("", ".", "..") for part in parts):
        raise FindingImportError("Finding file path escapes or ambiguously addresses the workspace")
    return path.as_posix()

def _line(value, field):
    if isinstance(value, bool) or not isinstance(value, int) or value < 1 or value > 10_000_000:
        raise FindingImportError(f"{field} must be a positive bounded line number")
    return value

def normalize_finding(item):
    if not isinstance(item, dict):
        raise FindingImportError("Each finding must be a JSON object")
    severity = item.get("severity")
    if not isinstance(severity, str) or severity not in SEVERITIES:
        raise FindingImportError("Unsupported finding severity")
    validation = item.get("validation", "pending")
    if not isinstance(validation, str) or validation not in VALIDATIONS:
        raise FindingImportError("Unsupported validation status")
    cwe = _text(item.get("cwe"), "cwe", 16)
    if not CWE_PATTERN.fullmatch(cwe):
        raise FindingImportError("Invalid CWE identifier")
    line = _line(item.get("line"), "line")
    end_line = _line(item.get("endLine"), "endLine")
    if end_line < line:
        raise FindingImportError("endLine must be greater than or equal to line")
    return {
        "source": "openhack",
        "id": _text(item.get("id", "unassigned"), "id", 128),
        "title": _text(item.get("title"), "title", 180),
        "severity": severity,
        "cwe": cwe,
        "file": _relative_source_path(item.get("file")),
        "line": line,
        "end_line": end_line,
        "summary": _text(item.get("summary"), "summary", 5000),
        "evidence": _text(item.get("evidence"), "evidence", 6000),
        "data_flow": _text(item.get("dataFlow"), "dataFlow", 5000),
        "impact": _text(item.get("impact"), "impact", 3000),
        "remediation": _text(item.get("remediation"), "remediation", 5000),
        "validation": validation,
        "poc_imported": False,
        "execution_performed": False,
    }

def parse_openhack_report(raw):
    if not isinstance(raw, (bytes, bytearray)):
        raise FindingImportError("Report input must be bytes")
    if not raw or len(raw) > MAX_REPORT_BYTES:
        raise FindingImportError("Report size outside allowed bounds")
    try:
        report = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise FindingImportError("Report is not valid UTF-8 JSON") from exc
    if not isinstance(report, dict) or isinstance(report.get("version"), bool) or report.get("version") != 1:
        raise FindingImportError("Unsupported OpenHack report envelope")
    findings = report.get("findings")
    if not isinstance(findings, list) or len(findings) > MAX_FINDINGS:
        raise FindingImportError("Finding collection outside allowed bounds")
    normalized = [normalize_finding(item) for item in findings]
    ids = [item["id"] for item in normalized]
    if len(ids) != len(set(ids)):
        raise FindingImportError("Duplicate finding IDs in report")
    return {
        "schema_version": 1,
        "source": "openhack",
        "project": _text(report.get("project", "unknown"), "project", 300),
        "state": _text(report.get("state", "unknown"), "state", 32),
        "findings": normalized,
        "poc_scripts_discarded": True,
        "execution_performed": False,
    }
