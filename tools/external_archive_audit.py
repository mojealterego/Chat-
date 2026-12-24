#!/usr/bin/env python3
"""Fail-closed, read-only ZIP intake audit for third-party source archives."""
from __future__ import annotations
import argparse, hashlib, json, stat, zipfile
from pathlib import Path, PurePosixPath

MAX_ARCHIVE_BYTES = 200 * 1024 * 1024
MAX_ENTRY_BYTES = 256 * 1024 * 1024
MAX_TOTAL_EXPANDED_BYTES = 1024 * 1024 * 1024
MAX_ENTRIES = 20_000
MAX_COMPRESSION_RATIO = 200

class ArchiveAuditError(ValueError):
    pass

def _safe_name(raw: str) -> str:
    if not raw or "\x00" in raw or "\\" in raw:
        raise ArchiveAuditError(f"Unsafe archive path: {raw!r}")
    path = PurePosixPath(raw)
    normalized = raw[:-1] if raw.endswith("/") else raw
    parts = normalized.split("/")
    if path.is_absolute() or any(part in ("", ".", "..") for part in parts):
        raise ArchiveAuditError(f"Path traversal or ambiguous path: {raw!r}")
    if any(":" in part for part in parts):
        raise ArchiveAuditError(f"Drive-qualified path is not allowed: {raw!r}")
    return path.as_posix().rstrip("/")

def audit_zip(path: Path) -> dict:
    if not path.is_file():
        raise ArchiveAuditError(f"Archive does not exist or is not a regular file: {path}")
    archive_size = path.stat().st_size
    if archive_size <= 0 or archive_size > MAX_ARCHIVE_BYTES:
        raise ArchiveAuditError(f"Archive size outside allowed bounds: {archive_size}")
    try:
        archive = zipfile.ZipFile(path)
    except (OSError, zipfile.BadZipFile) as exc:
        raise ArchiveAuditError(f"Invalid ZIP archive: {exc}") from exc
    with archive:
        infos = archive.infolist()
        if not infos or len(infos) > MAX_ENTRIES:
            raise ArchiveAuditError(f"Entry count outside allowed bounds: {len(infos)}")
        seen, files, suspicious = set(), [], []
        total_expanded = 0
        for info in infos:
            name = _safe_name(info.filename)
            if not name:
                continue
            folded = name.casefold()
            if folded in seen:
                raise ArchiveAuditError(f"Duplicate path (case-insensitive): {name}")
            seen.add(folded)
            mode = (info.external_attr >> 16) & 0xFFFF
            file_type = stat.S_IFMT(mode)
            if file_type == stat.S_IFLNK:
                raise ArchiveAuditError(f"Symbolic links are not accepted: {name}")
            if file_type not in (0, stat.S_IFREG, stat.S_IFDIR):
                raise ArchiveAuditError(f"Special filesystem entry is not accepted: {name}")
            if info.flag_bits & 0x1:
                raise ArchiveAuditError(f"Encrypted ZIP entry is not accepted: {name}")
            if info.file_size < 0 or info.file_size > MAX_ENTRY_BYTES:
                raise ArchiveAuditError(f"Entry size outside allowed bounds: {name}")
            total_expanded += info.file_size
            if total_expanded > MAX_TOTAL_EXPANDED_BYTES:
                raise ArchiveAuditError("Total expanded size exceeds configured limit")
            if info.file_size and info.compress_size == 0:
                raise ArchiveAuditError(f"Invalid compressed size: {name}")
            if info.compress_size and info.file_size / info.compress_size > MAX_COMPRESSION_RATIO:
                raise ArchiveAuditError(f"Suspicious compression ratio: {name}")
            if info.is_dir():
                continue
            if name.lower().endswith((".apk", ".so", ".dll", ".exe", ".bin", ".img", ".deb")):
                suspicious.append({"path": name, "reason": "executable_or_binary_payload_requires_separate_review"})
            files.append({"path": name, "size_bytes": info.file_size,
                          "compressed_bytes": info.compress_size, "crc32": f"{info.CRC:08x}"})
        bad_member = archive.testzip()
        if bad_member is not None:
            raise ArchiveAuditError(f"ZIP CRC check failed for member: {bad_member}")
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return {"status": "PASS", "archive": path.name, "archive_size_bytes": archive_size,
            "archive_sha256": digest.hexdigest(), "entry_count": len(infos),
            "file_count": len(files), "expanded_bytes": total_expanded, "crc_check": "PASS",
            "paths_checked": True, "symlinks_rejected": True, "encrypted_entries_rejected": True,
            "suspicious_binary_payloads": suspicious, "files": files,
            "execution_performed": False, "extraction_performed": False}

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archives", nargs="+", type=Path)
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    reports, failures = [], []
    for path in args.archives:
        try:
            reports.append(audit_zip(path))
        except ArchiveAuditError as exc:
            failures.append({"archive": path.name, "status": "REJECTED", "error": str(exc)})
    result = {"status": "PASS" if not failures else "REJECTED", "reports": reports, "failures": failures}
    rendered = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if not failures else 2

if __name__ == "__main__":
    raise SystemExit(main())
