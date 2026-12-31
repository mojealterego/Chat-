#!/usr/bin/env python3
"""Build a deterministic, fail-closed provenance index without extracting sources."""
from __future__ import annotations

import argparse
import base64
import collections
import gzip
import hashlib
import io
import os
import json
from pathlib import Path
import re
import sys
import zipfile

try:
    from .external_archive_inventory import inspect_archive, safe_member_name, _open_zip_no_follow
    from .apk_stamp_sidecars import atomic_write_bytes
except ImportError:
    from external_archive_inventory import inspect_archive, safe_member_name, _open_zip_no_follow
    from apk_stamp_sidecars import atomic_write_bytes

STATES = {"PENDING", "PRESERVED", "QUARANTINED", "REVIEWED_NO_CHANGE", "IMPROVED"}
SOURCE_AVAILABILITY = {"AVAILABLE", "IRRECOVERABLE", "UNVERIFIED", "QUARANTINED"}
MANIFEST = "source-archives/archive-manifest.json"
INTAKE = "source-archives/intake/chatplus-intake-48.json"
APK = "apkm/package-audit-2632129.json"
MEMBERS = "source-archives/provenance/members"
INDEX = "source-archives/provenance/index.json"
HINTS = "source-archives/provenance/revision-hints.json"
HEX = re.compile(r"[0-9a-f]{64}")
# Archive-level license declarations from the existing batch-002 report.
LICENSES_002 = {
    "Antigravity-Android-main.zip": "No recognized license",
    "Antigravity-main.zip": "AGPL-3.0",
    "antigravity-sdk-python-main.zip": "Apache-2.0",
    "antigravity-cli-main.zip": "No license found",
    "open-iov-master.zip": "BSD-3-Clause; GPL/BSD components",
    "ion-intl-tel-input-master.zip": "MIT",
    "dcache-master.zip": "AGPL-3.0/LGPL/BSD",
}
POLICY = "No source import until file-level provenance, rights and review are established."


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(value):
    require(isinstance(value, str) and HEX.fullmatch(value) is not None, "Invalid SHA-256")
    return value


def count(value):
    require(type(value) is int and value >= 0, "Invalid nonnegative count")
    return value


def read_json(path):
    def pairs(items):
        result = {}
        for key, value in items:
            require(key not in result, "Duplicate JSON key")
            result[key] = value
        return result
    return json.loads(path.read_bytes(), object_pairs_hook=pairs)


def render(data):
    return (json.dumps(data, ensure_ascii=True, sort_keys=True, indent=2) + "\n").encode()


def archive_rows(root):
    manifest = read_json(root / MANIFEST)
    intake = read_json(root / INTAKE)
    require(manifest["schema_version"] == 1, "Unsupported archive manifest")
    rows = {}
    for entry, source in [(x, MANIFEST) for x in manifest["archives"]] + [(x, INTAKE) for x in intake]:
        name = entry.get("name", entry.get("archive"))
        require(isinstance(name, str) and name and Path(name).name == name and "\\" not in name, "Unsafe archive label")
        raw_sha = entry["sha256"]
        valid_sha = isinstance(raw_sha, str) and HEX.fullmatch(raw_sha) is not None
        # Preserve corrupt historical receipts explicitly; never manufacture a digest.
        sha = raw_sha if valid_sha else None
        identity = sha or ("unresolved:" + entry["batch"] + ":" + name)
        require(identity not in rows, "Duplicate canonical archive identity")
        status = entry.get("review", entry.get("status", "PENDING"))
        require(status in STATES, "Invalid review status")
        license_claim = entry.get("license") or LICENSES_002.get(name)
        rows[identity] = {
            "id": identity, "source": name, "source_evidence": source,
            "revision": {"kind": "archive_sha256" if valid_sha else "UNRESOLVED", "value": sha, "upstream_commit": None},
            "sha256": sha, "reported_sha256": raw_sha, "bytes": count(entry["bytes"]),
            "batch": entry.get("batch", "intake-48"),
            "entries": count(entry["entries"]),
            "expected_regular_files": count(entry["files"]) if "files" in entry else None,
            "license": {"claim": license_claim, "assessment": entry.get("assessment"),
                        "candidates": entry.get("license_candidates", []),
                        "file_level_verified": False},
            "status": status, "decision": entry.get("reason", POLICY),
            "source_availability": "AVAILABLE" if valid_sha else "UNVERIFIED",
            "source_disposition": ("Archive bytes are represented by a valid receipt;"
                                   " member evidence is evaluated separately."
                                   if valid_sha else
                                   "Historical receipt has no valid SHA-256; source identity is unresolved."),
            "reported_crc": entry.get("crc"),
            "flagged_entries_reported": entry.get("flagged"),
        }
    for duplicate in manifest["duplicate_submissions"]:
        sha = digest(duplicate["sha256"])
        require(sha in rows and rows[sha]["batch"] == duplicate["duplicate_of_batch"]
                and rows[sha]["source"] == duplicate["duplicate_of_name"], "Broken duplicate reference")
    # Cross-check the legacy aggregate receipts against the canonical archive digests.
    for source in ("docs/integrations/batch-002-archive-inventory.json",
                   "docs/integrations/external-archive-inventory.json"):
        for receipt in read_json(root / source)["archives"]:
            sha = digest(receipt["sha256"])
            require(sha in rows and rows[sha]["source"] == receipt["name"]
                    and rows[sha]["expected_regular_files"] == receipt["files"], "Conflicting archive receipt")
    return rows, manifest["duplicate_submissions"]


def revision_hint(row, zip_path):
    """Read only a Git-style 40-hex ZIP comment from the exact digest-bound bytes."""
    with _open_zip_no_follow(str(zip_path)) as stream:
        before = os.fstat(stream.fileno())
        require(before.st_size == row["bytes"], "Archive size mismatch")
        require(hashlib.file_digest(stream, "sha256").hexdigest() == row["sha256"], "Archive SHA-256 mismatch")
        stream.seek(0)
        with zipfile.ZipFile(stream) as archive:
            comment = archive.comment
        after = os.fstat(stream.fileno())
        require((before.st_size, before.st_mtime_ns, before.st_ctime_ns) ==
                (after.st_size, after.st_mtime_ns, after.st_ctime_ns), "Archive changed")
    return comment.decode("ascii") if re.fullmatch(rb"[0-9a-f]{40}", comment) else None


def scan(root, sha, zip_path):
    rows, _ = archive_rows(root)
    require(sha in rows and rows[sha]["sha256"] == sha, "Unknown archive SHA-256")
    row = rows[sha]
    records = inspect_archive(str(zip_path), expected_sha256=sha, expected_bytes=row["bytes"])
    require(len(records) == row["entries"], "Archive entry count mismatch")
    # Every ZIP entry is retained, even duplicate names or rejected paths. Ordinal
    # is the identity within the immutable ZIP; path is data, never a filesystem target.
    files = []
    for ordinal, rec in enumerate(records):
        status = "QUARANTINED" if rec.status == "REJECTED" or row["status"] == "QUARANTINED" else "PENDING"
        files.append([ordinal, rec.path, rec.kind, rec.size_bytes, rec.sha256, status, list(rec.reasons)])
    report = {"schema": 1, "archive_sha256": sha, "entries": files}
    validate_members(row, report)
    return report


def validate_members(row, report):
    require(report["schema"] == 1 and report["archive_sha256"] == row["sha256"], "Wrong member report identity")
    records = report["entries"]
    require(isinstance(records, list) and len(records) == row["entries"], "Incomplete member report")
    regular = hashed = rejected = 0
    for ordinal, record in enumerate(records):
        require(isinstance(record, list) and len(record) == 7, "Invalid member record")
        i, path, kind, size, sha, status, reasons = record
        require(type(i) is int and i == ordinal and isinstance(path, str), "Invalid member identity")
        require(kind in ("file", "directory", "symlink", "special") and status in ("PENDING", "QUARANTINED"), "Invalid intake state")
        count(size)
        require(isinstance(reasons, list) and all(isinstance(reason, str) for reason in reasons), "Invalid rejection reasons")
        if sha is not None:
            digest(sha)
            require(kind == "file" and not reasons and safe_member_name(path)[0], "Hash of rejected or non-file member")
            hashed += 1
        if kind == "file":
            regular += 1
            require(sha is not None or (status == "QUARANTINED" and reasons), "Unhashed file lacks rejection")
        if reasons:
            require(status == "QUARANTINED" and sha is None, "Rejected member promoted")
            rejected += 1
        if row["status"] == "QUARANTINED":
            require(status == "QUARANTINED", "Archive quarantine bypassed")
    # Legacy counts can include symlinks; never invent matching regular counts.
    expected = row["expected_regular_files"]
    return {"regular_files": regular, "hashed_files": hashed, "rejected_entries": rejected,
            "legacy_regular_count_match": None if expected is None else expected == regular}


def apk_rows(root):
    report = read_json(root / APK)
    files = []
    for item in report["manifest_payload_files"] + report["meta_inf_files"]:
        name = item["name"]
        sha = item.get("sha256")
        if sha is not None:
            digest(sha)
        stored = item.get("stored_repository_path")
        if stored:
            payload = base64.b64decode(b"".join((root / stored).read_bytes().split()), validate=True)
            require(hashlib.sha256(payload).hexdigest() == sha, "Stored APK metadata digest mismatch")
        availability = "AVAILABLE" if sha else "IRRECOVERABLE"
        files.append({"source": "com.openai.chatgpt", "revision": report["release"]["version_code"],
                      "path": name if not stored else "META-INF/" + name, "sha256": sha,
                      "bytes": item.get("size_bytes"), "license": None, "status": "PRESERVED" if sha else "PENDING",
                      "source_availability": availability,
                      "source_disposition": ("Payload is present and hash-bound."
                                             if sha else
                                             "Original payload is unavailable in reachable evidence; retained as explicit missing source."),
                      "decision": "Static reference only; not eligible for product import.",
                      "evidence": "VERIFIED_LOCAL" if stored else ("REPORTED" if sha else "MISSING")})
    require(len({x["path"] for x in files}) == len(files), "Duplicate APK path")
    return sorted(files, key=lambda x: x["path"])


def integration_rows(root, sources):
    """Fingerprint checked-in adapters/review patches, without claiming source equivalence."""
    mapping = {
        "paula-x": "PAULA_X_PRODUCTION_PACKAGE_v1.0.0.zip",
        "router-scan": "rs-module-main.zip",
        "searchsploit": "searchsploit-module-main.zip",
        "termux-nethunter": "TermuxToNethunter-main.zip",
        "zenoh": "zenoh-main.zip",
    }
    by_name = {row["source"]: row for row in sources.values()}
    result = []
    for path in sorted((root / "integrations").rglob("*")):
        if path.is_dir():
            continue
        rel = path.relative_to(root)
        require(not path.is_symlink() and path.is_file(), "Unsafe integration file")
        require(rel.parts[1] in mapping, "Unregistered integration directory")
        source = by_name[mapping[rel.parts[1]]]
        payload = path.read_bytes()
        result.append({"path": rel.as_posix(), "sha256": hashlib.sha256(payload).hexdigest(),
                       "bytes": len(payload), "source_archive_sha256": source["sha256"],
                       "source": source["source"], "revision": source["revision"],
                       "license": {"upstream_claim": source["license"]["claim"], "file_level_verified": False},
                       "status": "PENDING", "decision": "Existing first-party adapter or review patch; source-file/license verification pending; do not infer byte equivalence."})
    return result


def build(root):
    rows, duplicates = archive_rows(root)
    hints = root / HINTS
    if hints.exists():
        for sha, hint in read_json(hints).items():
            require(sha in rows and rows[sha]["sha256"] == sha, "Unknown revision hint source")
            require(hint is None or (isinstance(hint, str) and re.fullmatch(r"[a-f0-9]{40}", hint)), "Invalid revision hint")
            rows[sha]["revision"]["upstream_commit"] = hint
            rows[sha]["revision"]["upstream_commit_evidence"] = "ZIP_COMMENT_UNVERIFIED" if hint else "NO_GIT_COMMENT"
    available = root / MEMBERS
    report_paths = sorted(available.glob("*.json.gz"))
    for path in report_paths:
        sha = path.name.removesuffix(".json.gz")
        require(sha in rows and rows[sha]["sha256"] == sha, "Orphan member report")
        # A report is an evidence receipt, not authentication of upstream code.
        raw = path.read_bytes()
        with gzip.GzipFile(fileobj=io.BytesIO(raw)) as stream:
            decoded = stream.read(256 * 1024 * 1024 + 1)
        require(len(decoded) <= 256 * 1024 * 1024, "Member report exceeds size limit")
        report = json.loads(decoded)
        stats = validate_members(rows[sha], report)
        rows[sha]["members"] = dict(stats, report=str(path.relative_to(root)),
                                    report_sha256=hashlib.sha256(raw).hexdigest(), evidence="LOCAL_SCAN_RECEIPT")
    for row in rows.values():
        if "members" not in row:
            row["members"] = {"evidence": "MISSING", "report": None}
            if row["source_availability"] == "AVAILABLE":
                row["source_availability"] = "IRRECOVERABLE"
                row["source_disposition"] = (
                    "Original archive bytes/member report are unavailable in reachable evidence; "
                    "retained as IRRECOVERABLE and excluded from import."
                )
    apk = apk_rows(root)
    coverage = collections.Counter(row["members"]["evidence"] for row in rows.values())
    availability = collections.Counter(row["source_availability"] for row in rows.values())
    apk_availability = collections.Counter(row["source_availability"] for row in apk)
    return {"schema": 1, "algorithm": "SHA-256", "archives": sorted(rows.values(), key=lambda x: x["id"]),
            "duplicate_submissions": duplicates, "apk_files": apk, "integration_files": integration_rows(root, rows),
            "summary": {"unique_archives": len(rows), "archive_member_reports": coverage["LOCAL_SCAN_RECEIPT"],
                        "missing_member_reports": coverage["MISSING"],
                        "source_availability": dict(sorted(availability.items())),
                        "apk_source_availability": dict(sorted(apk_availability.items())),
                        "irrecoverable_sources": availability["IRRECOVERABLE"] + apk_availability["IRRECOVERABLE"],
                        "unverified_sources": availability["UNVERIFIED"] + apk_availability["UNVERIFIED"],
                        "zip_commit_hints": sum(bool(x["revision"]["upstream_commit"]) for x in rows.values()),
                        "invalid_archive_receipts": sum(x["sha256"] is None for x in rows.values()),
                        "hashed_zip_members": sum(x["members"].get("hashed_files", 0) for x in rows.values()),
                        "apk_files": len(apk), "missing_apk_files": sum(x["sha256"] is None for x in apk),
                        "rejected_zip_entries": sum(x["members"].get("rejected_entries", 0) for x in rows.values()),
                        "legacy_count_conflicts": sum(x["members"].get("legacy_regular_count_match") is False for x in rows.values())}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    subs = parser.add_subparsers(dest="action", required=True)
    index = subs.add_parser("build")
    index.add_argument("--check", action="store_true")
    index.add_argument("--require-complete", action="store_true")
    index.add_argument("--require-verified", action="store_true",
                       help="fail when any source remains unavailable or unverified")
    scan_parser = subs.add_parser("scan")
    scan_parser.add_argument("sha256")
    scan_parser.add_argument("zip", type=Path)
    hints_parser = subs.add_parser("hints")
    hints_parser.add_argument("directories", nargs="+", type=Path)
    try:
        args = parser.parse_args(argv)
        if args.action == "scan":
            sha = digest(args.sha256)
            receipt = scan(args.root, sha, args.zip)
            atomic_write_bytes(args.root / MEMBERS / (sha + ".json.gz"), gzip.compress(render(receipt), mtime=0))
            return 0
        if args.action == "hints":
            rows, _ = archive_rows(args.root)
            known = {row["source"]: row for row in rows.values() if row["sha256"]}
            hints_path = args.root / HINTS
            hints = read_json(hints_path) if hints_path.exists() else {}
            for directory in args.directories:
                for path in sorted(directory.glob("*.zip")):
                    require(path.name in known, "Unknown ZIP label")
                    row = known[path.name]
                    hints[row["sha256"]] = revision_hint(row, path)
            atomic_write_bytes(hints_path, render(hints))
            return 0
        data = build(args.root)
        rendered = render(data)
        path = args.root / INDEX
        if args.check:
            require(path.read_bytes() == rendered, "Registry is stale; run build")
        else:
            atomic_write_bytes(path, rendered)
        print(json.dumps(data["summary"], sort_keys=True))
        if args.require_complete and any(not row.get("source_availability") for row in data["archives"] + data["apk_files"]):
            return 2
        if getattr(args, "require_verified", False) and any(data["summary"][key] for key in ("irrecoverable_sources", "unverified_sources", "missing_apk_files", "invalid_archive_receipts", "legacy_count_conflicts", "rejected_zip_entries")):
            return 2
        return 0
    except (OSError, ValueError, KeyError, TypeError, EOFError) as exc:
        print(f"Provenance error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
