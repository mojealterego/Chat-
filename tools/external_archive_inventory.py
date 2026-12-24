#!/usr/bin/env python3
"""Create a non-extracting, per-member security inventory for supplied ZIP archives."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import stat
import sys
import tempfile
import unicodedata
import zipfile
from dataclasses import asdict, dataclass
from typing import Iterable

DEFAULT_MAX_FILES = 100_000
DEFAULT_MAX_MEMBER_BYTES = 2 * 1024**3
DEFAULT_MAX_TOTAL_BYTES = 8 * 1024**3
DEFAULT_MAX_RATIO = 500.0
CHUNK_SIZE = 1024 * 1024


@dataclass(frozen=True)
class MemberRecord:
    archive: str
    path: str
    kind: str
    size_bytes: int
    compressed_bytes: int
    sha256: str | None
    crc32: str | None
    status: str
    reasons: tuple[str, ...]


def safe_member_name(name: str) -> tuple[bool, str]:
    if not name or "\x00" in name or "\\" in name:
        return False, "empty_or_platform_ambiguous_path"
    if name.startswith("/") or re.match(r"^[A-Za-z]:", name):
        return False, "absolute_path"
    parts = name.split("/")
    if any(part in ("", ".", "..") for part in parts):
        return False, "path_traversal_or_empty_segment"
    return True, ""


def hash_member(archive: zipfile.ZipFile, info: zipfile.ZipInfo) -> str:
    digest = hashlib.sha256()
    with archive.open(info, "r") as source:
        while True:
            chunk = source.read(CHUNK_SIZE)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def inspect_archive(
    path: str,
    *,
    max_files: int = DEFAULT_MAX_FILES,
    max_member_bytes: int = DEFAULT_MAX_MEMBER_BYTES,
    max_total_bytes: int = DEFAULT_MAX_TOTAL_BYTES,
    max_ratio: float = DEFAULT_MAX_RATIO,
) -> list[MemberRecord]:
    records: list[MemberRecord] = []
    seen: set[str] = set()
    total = 0

    with zipfile.ZipFile(path, "r") as archive:
        infos = archive.infolist()
        regular_count = sum(not item.is_dir() for item in infos)
        if regular_count > max_files:
            raise ValueError(f"{path}: file count {regular_count} exceeds limit {max_files}")

        for info in infos:
            name = info.filename
            is_dir = info.is_dir()
            mode = (info.external_attr >> 16) & 0o170000
            reasons: list[str] = []
            kind = "directory" if is_dir else "file"
            safe, reason = safe_member_name(name[:-1] if is_dir and name.endswith("/") else name)
            if not safe:
                reasons.append(reason)
            if mode == stat.S_IFLNK:
                kind = "symlink"
                reasons.append("symlink_not_followed")
            elif mode not in (0, stat.S_IFREG, stat.S_IFDIR):
                kind = "special"
                reasons.append("unsupported_special_file_type")
            if info.flag_bits & 0x1:
                reasons.append("encrypted_member_unsupported")
            canonical_name = unicodedata.normalize("NFC", name).casefold()
            if canonical_name in seen:
                reasons.append("duplicate_or_casefold_collision")
            seen.add(canonical_name)

            if is_dir:
                records.append(MemberRecord(
                    archive=os.path.basename(path),
                    path=name,
                    kind=kind,
                    size_bytes=0,
                    compressed_bytes=0,
                    sha256=None,
                    crc32=None,
                    status="REJECTED" if reasons else "DIRECTORY",
                    reasons=tuple(reasons),
                ))
                continue

            total += info.file_size
            if info.file_size > max_member_bytes:
                reasons.append("member_size_limit_exceeded")
            if total > max_total_bytes:
                reasons.append("archive_total_size_limit_exceeded")
            ratio = info.file_size / max(info.compress_size, 1)
            if ratio > max_ratio:
                reasons.append("compression_ratio_limit_exceeded")

            digest: str | None = None
            if not reasons:
                try:
                    digest = hash_member(archive, info)
                except (RuntimeError, zipfile.BadZipFile, OSError) as exc:
                    reasons.append(f"read_or_crc_error:{type(exc).__name__}")

            records.append(MemberRecord(
                archive=os.path.basename(path),
                path=name,
                kind=kind,
                size_bytes=info.file_size,
                compressed_bytes=info.compress_size,
                sha256=digest,
                crc32=f"{info.CRC:08x}",
                status="REJECTED" if reasons else "PASS",
                reasons=tuple(reasons),
            ))
    return records


def build_report(paths: Iterable[str], **limits: int | float) -> dict:
    all_records: list[MemberRecord] = []
    archive_results: list[dict] = []
    for path in paths:
        try:
            records = inspect_archive(path, **limits)
            all_records.extend(records)
            archive_results.append({
                "archive": os.path.basename(path),
                "status": "PASS" if all(r.status != "REJECTED" for r in records) else "REJECTED",
                "members": len(records),
                "regular_files": sum(r.kind == "file" for r in records),
                "passed_files": sum(r.status == "PASS" for r in records),
                "rejected": sum(r.status == "REJECTED" for r in records),
            })
        except (OSError, zipfile.BadZipFile, ValueError) as exc:
            archive_results.append({
                "archive": os.path.basename(path),
                "status": "ERROR",
                "error": f"{type(exc).__name__}: {exc}",
            })

    return {
        "schema_version": 1,
        "algorithm": "SHA-256",
        "archives": archive_results,
        "summary": {
            "archives": len(archive_results),
            "members": len(all_records),
            "regular_files": sum(r.kind == "file" for r in all_records),
            "passed_files": sum(r.status == "PASS" for r in all_records),
            "rejected_entries": sum(r.status == "REJECTED" for r in all_records),
        },
        "members": [asdict(record) for record in all_records],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", nargs="+", help="ZIP archives to inspect")
    parser.add_argument("--output", required=True, help="JSON report output path")
    parser.add_argument("--max-files", type=int, default=DEFAULT_MAX_FILES)
    parser.add_argument("--max-member-bytes", type=int, default=DEFAULT_MAX_MEMBER_BYTES)
    parser.add_argument("--max-total-bytes", type=int, default=DEFAULT_MAX_TOTAL_BYTES)
    parser.add_argument("--max-ratio", type=float, default=DEFAULT_MAX_RATIO)
    args = parser.parse_args(argv)

    if (
        min(args.max_files, args.max_member_bytes, args.max_total_bytes) <= 0
        or not math.isfinite(args.max_ratio)
        or args.max_ratio <= 0
    ):
        parser.error("all resource limits must be finite and positive")

    report = build_report(
        args.archives,
        max_files=args.max_files,
        max_member_bytes=args.max_member_bytes,
        max_total_bytes=args.max_total_bytes,
        max_ratio=args.max_ratio,
    )
    output = os.path.abspath(args.output)
    os.makedirs(os.path.dirname(output), exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".archive-inventory-", suffix=".tmp", dir=os.path.dirname(output))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as target:
            json.dump(report, target, indent=2, ensure_ascii=False)
            target.write("\n")
            target.flush()
            os.fsync(target.fileno())
        os.replace(temporary, output)
    except Exception:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise

    print(json.dumps(report["summary"], ensure_ascii=False))
    return 0 if all(item["status"] == "PASS" for item in report["archives"]) and report["summary"]["rejected_entries"] == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
