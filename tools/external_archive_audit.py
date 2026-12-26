#!/usr/bin/env python3
"""Fail-closed, read-only ZIP intake audit using immutable no-follow snapshots."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import stat
import unicodedata
import zipfile
from pathlib import Path, PurePosixPath

try:
    from .apk_stamp_sidecars import StampCertificateError, _open_directory_chain, _read_regular_at, write_report
except ImportError:
    from apk_stamp_sidecars import StampCertificateError, _open_directory_chain, _read_regular_at, write_report

MAX_ARCHIVE_BYTES = 200 * 1024 * 1024
MAX_ENTRY_BYTES = 256 * 1024 * 1024
MAX_TOTAL_EXPANDED_BYTES = 1024 * 1024 * 1024
MAX_ENTRIES = 20_000
MAX_COMPRESSION_RATIO = 200.0
EXECUTABLE_SUFFIXES = (".apk", ".so", ".dll", ".exe", ".bin", ".img", ".deb")


class ArchiveAuditError(ValueError):
    """Raised when an external ZIP archive violates intake policy."""


def _safe_name(raw: str) -> str:
    if not isinstance(raw, str) or not raw or "\x00" in raw or "\\" in raw:
        raise ArchiveAuditError(f"Unsafe archive path: {raw!r}")
    normalized = raw[:-1] if raw.endswith("/") else raw
    parts = normalized.split("/")
    path = PurePosixPath(raw)
    if (
        not normalized
        or path.is_absolute()
        or any(part in ("", ".", "..") for part in parts)
        or any(":" in part for part in parts)
    ):
        raise ArchiveAuditError(f"Path traversal or ambiguous path: {raw!r}")
    return "/".join(parts)


def _read_archive_snapshot(path: Path) -> bytes:
    path = Path(path)
    if not path.name or path.name in (".", ".."):
        raise ArchiveAuditError("Archive input must identify a regular file.")
    try:
        parent_fd = _open_directory_chain(path.parent)
        try:
            raw = _read_regular_at(parent_fd, path.name, MAX_ARCHIVE_BYTES)
        finally:
            import os
            os.close(parent_fd)
    except (OSError, StampCertificateError) as exc:
        raise ArchiveAuditError(f"Cannot securely read archive {path.name}: {exc}") from exc
    if not raw:
        raise ArchiveAuditError("Archive is empty.")
    return raw


def audit_zip(path: Path) -> dict:
    path = Path(path)
    raw = _read_archive_snapshot(path)
    archive_size = len(raw)
    digest = hashlib.sha256(raw).hexdigest()

    try:
        archive_context = zipfile.ZipFile(io.BytesIO(raw), "r")
    except (OSError, zipfile.BadZipFile, ValueError) as exc:
        raise ArchiveAuditError(f"Invalid ZIP archive: {exc}") from exc

    try:
        with archive_context as archive:
            infos = archive.infolist()
            if not infos or len(infos) > MAX_ENTRIES:
                raise ArchiveAuditError(f"Entry count outside allowed bounds: {len(infos)}")

            seen: dict[str, tuple[str, bool]] = {}
            files: list[dict] = []
            suspicious: list[dict] = []
            total_expanded = 0

            for info in infos:
                name = _safe_name(info.filename)
                mode = (info.external_attr >> 16) & 0xFFFF
                file_type = stat.S_IFMT(mode)
                is_directory = info.is_dir()

                if file_type == stat.S_IFLNK:
                    raise ArchiveAuditError(f"Symbolic links are not accepted: {name}")
                if file_type not in (0, stat.S_IFREG, stat.S_IFDIR):
                    raise ArchiveAuditError(f"Special filesystem entry is not accepted: {name}")
                if is_directory and file_type == stat.S_IFREG:
                    raise ArchiveAuditError(f"Directory name has regular-file mode: {name}")
                if not is_directory and file_type == stat.S_IFDIR:
                    raise ArchiveAuditError(f"File name has directory mode: {name}")
                if info.flag_bits & 0x1:
                    raise ArchiveAuditError(f"Encrypted ZIP entry is not accepted: {name}")
                if info.file_size < 0 or info.compress_size < 0 or info.file_size > MAX_ENTRY_BYTES:
                    raise ArchiveAuditError(f"Entry size outside allowed bounds: {name}")
                if info.file_size and info.compress_size == 0:
                    raise ArchiveAuditError(f"Invalid compressed size: {name}")
                if info.compress_size and info.file_size / info.compress_size > MAX_COMPRESSION_RATIO:
                    raise ArchiveAuditError(f"Suspicious compression ratio: {name}")

                total_expanded += info.file_size
                if total_expanded > MAX_TOTAL_EXPANDED_BYTES:
                    raise ArchiveAuditError("Total expanded size exceeds configured limit.")

                canonical_name = unicodedata.normalize("NFC", name).casefold()
                prior = seen.get(canonical_name)
                if prior is not None:
                    raise ArchiveAuditError(
                        f"Duplicate or Unicode-casefold-colliding path: {name} conflicts with {prior[0]}"
                    )
                seen[canonical_name] = (name, is_directory)

                # Reject a file used as an ancestor of another entry and a path
                # whose ancestor was already declared as a regular file.
                parent = PurePosixPath(name).parent
                while str(parent) not in ("", "."):
                    ancestor = unicodedata.normalize("NFC", str(parent)).casefold()
                    existing = seen.get(ancestor)
                    if existing is not None and not existing[1]:
                        raise ArchiveAuditError(
                            f"Archive path is nested under a regular file: {name}"
                        )
                    parent = parent.parent
                if not is_directory:
                    prefix = canonical_name + "/"
                    if any(existing_name.startswith(prefix) for existing_name in seen):
                        raise ArchiveAuditError(
                            f"Regular file conflicts with an existing child path: {name}"
                        )

                if is_directory:
                    if info.file_size or info.compress_size:
                        raise ArchiveAuditError(f"Directory entry contains data: {name}")
                    continue

                lowered = name.casefold()
                if lowered.endswith(EXECUTABLE_SUFFIXES):
                    suspicious.append({
                        "path": name,
                        "reason": "executable_or_binary_payload_requires_separate_review",
                    })
                files.append({
                    "path": name,
                    "size_bytes": info.file_size,
                    "compressed_bytes": info.compress_size,
                    "crc32": f"{info.CRC:08x}",
                })

            try:
                bad_member = archive.testzip()
            except (OSError, RuntimeError, NotImplementedError, zipfile.BadZipFile) as exc:
                raise ArchiveAuditError(f"ZIP CRC/content validation failed: {exc}") from exc
            if bad_member is not None:
                raise ArchiveAuditError(f"ZIP CRC check failed for member: {bad_member}")

    except ArchiveAuditError:
        raise
    except (OSError, RuntimeError, NotImplementedError, zipfile.BadZipFile, ValueError) as exc:
        raise ArchiveAuditError(f"ZIP structure could not be fully inspected: {exc}") from exc

    return {
        "status": "PASS",
        "archive": path.name,
        "archive_size_bytes": archive_size,
        "archive_sha256": digest,
        "entry_count": len(infos),
        "file_count": len(files),
        "expanded_bytes": total_expanded,
        "crc_check": "PASS",
        "paths_checked": True,
        "symlinks_rejected": True,
        "encrypted_entries_rejected": True,
        "snapshot_consistency": True,
        "suspicious_binary_payloads": suspicious,
        "files": files,
        "execution_performed": False,
        "extraction_performed": False,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", nargs="+", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args(argv)
    reports, failures = [], []
    for path in args.archives:
        try:
            reports.append(audit_zip(path))
        except (ArchiveAuditError, OSError) as exc:
            failures.append({
                "archive": path.name,
                "status": "REJECTED",
                "error": str(exc),
            })
    result = {
        "schema_version": 1,
        "status": "PASS" if not failures else "REJECTED",
        "reports": reports,
        "failures": failures,
    }
    rendered = json.dumps(result, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if args.json:
        try:
            write_report(args.json, result)
        except (OSError, StampCertificateError, TypeError, ValueError) as exc:
            parser.exit(2, f"ARCHIVE REPORT ERROR: {exc}\n")
    print(rendered, end="")
    return 0 if not failures else 2


if __name__ == "__main__":
    raise SystemExit(main())
