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
import unicodedata
from pathlib import Path, PurePosixPath
import zipfile
import zlib
from dataclasses import asdict, dataclass
from typing import Iterable

try:
    from .apk_stamp_sidecars import StampCertificateError, _open_directory_chain, write_report
except ImportError:
    from apk_stamp_sidecars import StampCertificateError, _open_directory_chain, write_report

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


def _open_zip_no_follow(path: str):
    """Return a binary stream opened through a pinned no-follow parent directory."""
    from contextlib import contextmanager

    @contextmanager
    def opened():
        source_path = os.path.abspath(os.fspath(path))
        parent, name = os.path.split(source_path)
        if not name or name in (".", ".."):
            raise ValueError("Archive path must identify a regular file.")
        parent_fd = _open_directory_chain(Path(parent))
        descriptor = None
        try:
            descriptor = os.open(
                name,
                os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK | getattr(os, "O_CLOEXEC", 0),
                dir_fd=parent_fd,
            )
            info = os.fstat(descriptor)
            if not stat.S_ISREG(info.st_mode):
                raise ValueError("Archive input is not a regular non-symlink file.")
            with os.fdopen(descriptor, "rb") as stream:
                descriptor = None
                yield stream
        except (OSError, StampCertificateError) as exc:
            raise ValueError(f"Cannot securely open archive {source_path}: {exc}") from exc
        finally:
            if descriptor is not None:
                os.close(descriptor)
            os.close(parent_fd)
    return opened()


def _validate_limits(
    max_files: int, max_member_bytes: int, max_total_bytes: int, max_ratio: float
) -> None:
    for label, value in (
        ("max_files", max_files),
        ("max_member_bytes", max_member_bytes),
        ("max_total_bytes", max_total_bytes),
    ):
        if type(value) is not int or value < 1:
            raise ValueError(f"{label} must be a positive integer.")
    if type(max_ratio) not in (int, float) or not math.isfinite(max_ratio) or max_ratio <= 0:
        raise ValueError("max_ratio must be a finite positive number.")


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
    if info.file_size < 0:
        raise ValueError(f"{info.filename}: negative declared uncompressed size")
    digest = hashlib.sha256()
    actual_size = 0
    with archive.open(info, "r") as source:
        while True:
            chunk = source.read(CHUNK_SIZE)
            if not chunk:
                break
            actual_size += len(chunk)
            if actual_size > info.file_size:
                raise ValueError(f"{info.filename}: stream exceeds declared uncompressed size")
            digest.update(chunk)
    if actual_size != info.file_size:
        raise ValueError(
            f"{info.filename}: stream size {actual_size} differs from declared size {info.file_size}"
        )
    return digest.hexdigest()


def inspect_archive(
    path: str,
    *,
    max_files: int = DEFAULT_MAX_FILES,
    max_member_bytes: int = DEFAULT_MAX_MEMBER_BYTES,
    max_total_bytes: int = DEFAULT_MAX_TOTAL_BYTES,
    max_ratio: float = DEFAULT_MAX_RATIO,
    expected_sha256: str | None = None,
    expected_bytes: int | None = None,
) -> list[MemberRecord]:
    _validate_limits(max_files, max_member_bytes, max_total_bytes, max_ratio)
    archive_label = os.path.basename(os.fspath(path))
    records: list[MemberRecord] = []

    with _open_zip_no_follow(path) as source:
        before = os.fstat(source.fileno())
        if expected_bytes is not None and before.st_size != expected_bytes:
            raise ValueError("Archive size mismatch")
        if expected_sha256 is not None:
            digest = hashlib.file_digest(source, "sha256").hexdigest()
            if digest != expected_sha256:
                raise ValueError("Archive SHA-256 mismatch")
            source.seek(0)
        try:
            archive = zipfile.ZipFile(source, "r")
        except (OSError, zipfile.BadZipFile, ValueError) as exc:
            raise ValueError(f"{archive_label}: invalid ZIP archive: {exc}") from exc

        with archive:
            infos = archive.infolist()
            if not infos:
                raise ValueError(f"{archive_label}: archive contains no entries.")
            if len(infos) > max_files:
                raise ValueError(
                    f"{archive_label}: entry count {len(infos)} exceeds limit {max_files}"
                )

            seen: dict[str, tuple[str, bool]] = {}
            total = 0
            planned: list[dict] = []

            # Phase 1: complete metadata preflight. No member data is read here.
            for info in infos:
                name = info.filename
                is_dir = info.is_dir()
                normalized_input = name[:-1] if is_dir and name.endswith("/") else name
                safe, reason = safe_member_name(normalized_input)
                mode = (info.external_attr >> 16) & 0o170000
                reasons: list[str] = []
                kind = "directory" if is_dir else "file"

                if not safe:
                    reasons.append(reason)
                if mode == stat.S_IFLNK:
                    kind = "symlink"
                    reasons.append("symlink_not_followed")
                elif mode not in (0, stat.S_IFREG, stat.S_IFDIR):
                    kind = "special"
                    reasons.append("unsupported_special_file_type")
                if is_dir and mode == stat.S_IFREG:
                    reasons.append("directory_with_regular_file_mode")
                if not is_dir and mode == stat.S_IFDIR:
                    reasons.append("file_with_directory_mode")
                if info.flag_bits & 0x1:
                    reasons.append("encrypted_member_unsupported")
                if info.file_size < 0 or info.compress_size < 0:
                    reasons.append("negative_member_size")
                if info.file_size > max_member_bytes:
                    reasons.append("member_size_limit_exceeded")
                if info.file_size and info.compress_size == 0:
                    reasons.append("invalid_compressed_size")
                ratio = info.file_size / max(info.compress_size, 1)
                if ratio > max_ratio:
                    reasons.append("compression_ratio_limit_exceeded")
                if is_dir and (info.file_size != 0 or info.compress_size != 0):
                    reasons.append("directory_entry_contains_payload")

                canonical_name = unicodedata.normalize("NFC", normalized_input).casefold()
                prior = seen.get(canonical_name)
                if prior is not None:
                    reasons.append("duplicate_or_casefold_collision")
                else:
                    seen[canonical_name] = (normalized_input, is_dir)

                parent = PurePosixPath(normalized_input).parent
                while str(parent) not in ("", "."):
                    ancestor = unicodedata.normalize("NFC", str(parent)).casefold()
                    ancestor_entry = seen.get(ancestor)
                    if ancestor_entry is not None and not ancestor_entry[1]:
                        reasons.append("path_nested_under_regular_file")
                        break
                    parent = parent.parent

                total += max(0, info.file_size)
                planned.append({
                    "info": info,
                    "name": normalized_input,
                    "kind": kind,
                    "reasons": reasons,
                })

            # A total expansion violation rejects every regular member. No
            # earlier file may receive PASS merely because it was visited first.
            total_over_limit = total > max_total_bytes
            if total_over_limit:
                for item in planned:
                    if item["kind"] not in ("directory",):
                        item["reasons"].append("archive_total_size_limit_exceeded")

            # Index all names before hashing: reject both sides of collisions
            # and detect ancestor conflicts in O(total path components).
            by_name = {}
            for item in planned:
                key = unicodedata.normalize("NFC", item["name"]).casefold()
                by_name.setdefault(key, []).append(item)
            for key, items in by_name.items():
                if len(items) > 1:
                    for item in items:
                        item["reasons"].append("duplicate_or_casefold_collision")
                parts = key.split("/")
                for i in range(1, len(parts)):
                    for ancestor in by_name.get("/".join(parts[:i]), ()):
                        if ancestor["kind"] == "file":
                            ancestor["reasons"].append("regular_file_conflicts_with_child_path")
                            for item in items:
                                item["reasons"].append("path_nested_under_regular_file")

            # Phase 2: hash only members from a fully preflighted archive.
            for item in planned:
                info = item["info"]
                name = item["name"]
                kind = item["kind"]
                reasons = list(dict.fromkeys(item["reasons"]))
                if kind == "directory":
                    records.append(MemberRecord(
                        archive=archive_label,
                        path=info.filename,
                        kind=kind,
                        size_bytes=info.file_size,
                        compressed_bytes=info.compress_size,
                        sha256=None,
                        crc32=f"{info.CRC:08x}",
                        status="REJECTED" if reasons else "DIRECTORY",
                        reasons=tuple(reasons),
                    ))
                    continue

                digest: str | None = None
                if not reasons:
                    try:
                        digest = hash_member(archive, info)
                    except (RuntimeError, NotImplementedError, zipfile.BadZipFile,
                            OSError, EOFError, zlib.error, ValueError) as exc:
                        reasons.append(f"read_or_crc_error:{type(exc).__name__}")

                records.append(MemberRecord(
                    archive=archive_label,
                    path=info.filename,
                    kind=kind,
                    size_bytes=info.file_size,
                    compressed_bytes=info.compress_size,
                    sha256=digest,
                    crc32=f"{info.CRC:08x}",
                    status="REJECTED" if reasons else "PASS",
                    reasons=tuple(reasons),
                ))
        after = os.fstat(source.fileno())
        if (before.st_size, before.st_mtime_ns, before.st_ctime_ns) != (
            after.st_size, after.st_mtime_ns, after.st_ctime_ns
        ):
            raise ValueError("Archive changed during inspection")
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
    try:
        write_report(Path(args.output), report)
    except (OSError, StampCertificateError, TypeError, ValueError) as exc:
        parser.exit(2, f"ARCHIVE INVENTORY REPORT ERROR: {exc}\\n")

    print(json.dumps(report["summary"], ensure_ascii=False))
    return 0 if all(item["status"] == "PASS" for item in report["archives"]) and report["summary"]["rejected_entries"] == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
