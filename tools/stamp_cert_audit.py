#!/usr/bin/env python3
"""Compare immutable detached Android stamp-certificate sidecars with APK entries.

This checks byte-level correspondence only. It does not validate APK signing blocks,
CMS signatures, signer identity, certificate trust, or installability.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import re
import stat
import zipfile
from pathlib import Path

try:
    from .apk_stamp_sidecars import (
        StampCertificateError,
        _open_directory_chain,
        _read_regular_at,
        write_report,
    )
except ImportError:
    from apk_stamp_sidecars import (
        StampCertificateError,
        _open_directory_chain,
        _read_regular_at,
        write_report,
    )

EXPECTED_LENGTH = 32
HEX_PATTERN = re.compile(r"^[0-9a-f]{64}$")
SIDECAR_NAME = re.compile(
    r"^split_config\.[a-z0-9][a-z0-9._-]*-stamp-cert-sha256$",
    re.IGNORECASE,
)
SIDECAR_SUFFIX = "-stamp-cert-sha256"
MAX_APK_BYTES = 250 * 1024 * 1024
MAX_ZIP_ENTRIES = 25_000
MAX_TOTAL_EXPANDED_BYTES = 512 * 1024 * 1024
MAX_STAMP_COMPRESSION_RATIO = 100.0


class StampAuditError(ValueError):
    """Raised when detached or embedded stamp data is malformed or unsafe."""


def _read_path_no_follow(path: Path, limit: int) -> bytes:
    path = Path(path)
    if not path.name or path.name in (".", ".."):
        raise StampAuditError("Input path must identify a regular file.")
    try:
        parent_fd = _open_directory_chain(path.parent)
        try:
            return _read_regular_at(parent_fd, path.name, limit)
        finally:
            os.close(parent_fd)
    except StampCertificateError as exc:
        raise StampAuditError(str(exc)) from exc
    except OSError as exc:
        raise StampAuditError(f"Cannot securely open {path.name}: {exc}") from exc


def read_exact_stamp(path: Path) -> bytes:
    """Read one detached sidecar through no-follow parent and file descriptors."""
    path = Path(path)
    if not SIDECAR_NAME.fullmatch(path.name):
        raise StampAuditError(f"Unexpected detached stamp filename: {path.name}")
    try:
        payload = _read_path_no_follow(path, EXPECTED_LENGTH)
    except StampAuditError:
        raise
    if len(payload) != EXPECTED_LENGTH:
        raise StampAuditError(
            f"{path.name}: expected exactly {EXPECTED_LENGTH} bytes, got {len(payload)}"
        )
    return payload


def _embedded_stamp_from_bytes(apk_bytes: bytes, apk_name: str) -> bytes:
    if not apk_bytes:
        raise StampAuditError(f"{apk_name}: APK file is empty.")
    try:
        with zipfile.ZipFile(io.BytesIO(apk_bytes), "r") as archive:
            infos = archive.infolist()
            if not infos or len(infos) > MAX_ZIP_ENTRIES:
                raise StampAuditError(
                    f"{apk_name}: ZIP entry count is outside allowed bounds: {len(infos)}"
                )
            total_expanded = sum(max(0, item.file_size) for item in infos)
            if total_expanded > MAX_TOTAL_EXPANDED_BYTES:
                raise StampAuditError(
                    f"{apk_name}: expanded ZIP size exceeds {MAX_TOTAL_EXPANDED_BYTES} bytes"
                )

            matches = [item for item in infos if item.filename == "stamp-cert-sha256"]
            if len(matches) != 1:
                raise StampAuditError(
                    f"{apk_name}: expected exactly one stamp-cert-sha256 entry, got {len(matches)}"
                )
            info = matches[0]
            mode = (info.external_attr >> 16) & 0xFFFF
            if stat.S_IFMT(mode) == stat.S_IFLNK:
                raise StampAuditError(f"{apk_name}: embedded stamp must not be a symlink")
            if info.flag_bits & 0x1:
                raise StampAuditError(f"{apk_name}: embedded stamp must not be encrypted")
            if info.file_size != EXPECTED_LENGTH:
                raise StampAuditError(
                    f"{apk_name}: embedded stamp has invalid size {info.file_size}"
                )
            if info.compress_size == 0:
                raise StampAuditError(f"{apk_name}: embedded stamp has invalid compressed size")
            if info.file_size / info.compress_size > MAX_STAMP_COMPRESSION_RATIO:
                raise StampAuditError(f"{apk_name}: embedded stamp compression ratio is invalid")

            payload = archive.read(info)
            if len(payload) != EXPECTED_LENGTH:
                raise StampAuditError(
                    f"{apk_name}: embedded stamp stream has invalid size {len(payload)}"
                )
            return payload
    except (zipfile.BadZipFile, OSError, RuntimeError, NotImplementedError) as exc:
        raise StampAuditError(f"{apk_name}: invalid or unreadable ZIP/APK: {exc}") from exc


def embedded_stamp(apk_path: Path) -> bytes:
    """Read an APK once through no-follow descriptors and inspect that immutable snapshot."""
    apk_path = Path(apk_path)
    try:
        apk_bytes = _read_path_no_follow(apk_path, MAX_APK_BYTES)
    except StampAuditError:
        raise
    return _embedded_stamp_from_bytes(apk_bytes, apk_path.name)


def _directory_names(directory_fd: int) -> list[str]:
    try:
        return os.listdir(directory_fd)
    except OSError as exc:
        raise StampAuditError(f"Cannot enumerate pinned directory: {exc}") from exc


def audit_directory(directory: Path, apk_directory: Path | None = None) -> dict:
    """Audit the detached sidecar directory against its corresponding APK splits."""
    directory = Path(directory)
    apk_root = Path(apk_directory) if apk_directory is not None else directory
    try:
        stamp_fd = _open_directory_chain(directory)
    except (OSError, StampCertificateError) as exc:
        raise StampAuditError(f"Stamp directory is not a safe real directory: {exc}") from exc

    apk_fd: int | None = None
    try:
        try:
            apk_fd = _open_directory_chain(apk_root)
        except (OSError, StampCertificateError) as exc:
            raise StampAuditError(f"APK directory is not a safe real directory: {exc}") from exc

        all_names = _directory_names(stamp_fd)
        candidate_names = [
            name for name in all_names
            if name.startswith("split_config.") and name.casefold().endswith(SIDECAR_SUFFIX)
        ]
        if not candidate_names:
            raise StampAuditError("No split_config.*-stamp-cert-sha256 files found.")
        if any(not SIDECAR_NAME.fullmatch(name) for name in candidate_names):
            raise StampAuditError("Stamp directory contains a non-canonical sidecar filename.")
        folded_names = [name.casefold() for name in candidate_names]
        if len(folded_names) != len(set(folded_names)):
            raise StampAuditError("Stamp directory contains case-insensitive duplicate sidecar names.")

        records: list[dict] = []
        failures: list[str] = []
        seen_payloads: dict[str, list[str]] = {}

        for filename in sorted(candidate_names, key=str.casefold):
            split_name = filename[len("split_config."):-len(SIDECAR_SUFFIX)]
            apk_name = f"split_config.{split_name}.apk"
            try:
                detached = _read_regular_at(stamp_fd, filename, EXPECTED_LENGTH)
                if len(detached) != EXPECTED_LENGTH:
                    raise StampAuditError(
                        f"{filename}: expected exactly {EXPECTED_LENGTH} bytes, got {len(detached)}"
                    )
                apk_bytes = _read_regular_at(apk_fd, apk_name, MAX_APK_BYTES)
                embedded = _embedded_stamp_from_bytes(apk_bytes, apk_name)
                detached_sha = hashlib.sha256(detached).hexdigest()
                embedded_sha = hashlib.sha256(embedded).hexdigest()
                matches = detached == embedded
                record = {
                    "file": filename,
                    "apk": apk_name,
                    "length_bytes": len(detached),
                    "certificate_fingerprint_hex": detached.hex(),
                    "file_sha256": detached_sha,
                    "embedded_file_sha256": embedded_sha,
                    "matches_embedded": matches,
                    "status": "PASS" if matches else "MISMATCH",
                }
                seen_payloads.setdefault(detached.hex(), []).append(filename)
                if not matches:
                    failures.append(filename)
            except (OSError, StampCertificateError, StampAuditError) as exc:
                record = {
                    "file": filename,
                    "apk": apk_name,
                    "status": "ERROR",
                    "error": str(exc),
                }
                failures.append(filename)
            records.append(record)

        fingerprints = sorted(seen_payloads)
        return {
            "schema_version": 1,
            "algorithm_for_file_hash": "SHA-256",
            "stamp_payload_bytes": EXPECTED_LENGTH,
            "files_found": len(candidate_names),
            "files_passed": sum(record["status"] == "PASS" for record in records),
            "files_mismatched": sum(record["status"] == "MISMATCH" for record in records),
            "files_errored": sum(record["status"] == "ERROR" for record in records),
            "failures": failures,
            "unique_detached_certificate_fingerprints": fingerprints,
            "duplicate_fingerprint_groups": [
                {"fingerprint": fingerprint, "files": names}
                for fingerprint, names in sorted(seen_payloads.items())
                if len(names) > 1
            ],
            "records": records,
            "verification_scope": "detached-versus-embedded-stamp-consistency-only",
            "apk_signature_verified": False,
            "signer_identity_verified": False,
            "security_boundary": (
                "This checks that each detached 32-byte sidecar matches the corresponding "
                "APK stamp-cert-sha256 ZIP entry. It does not cryptographically validate "
                "APK signing blocks, CMS signatures, signer identity or certificate trust."
            ),
        }
    finally:
        if apk_fd is not None:
            os.close(apk_fd)
        os.close(stamp_fd)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stamps", type=Path, required=True)
    parser.add_argument("--apks", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        report = audit_directory(args.stamps, args.apks)
        write_report(args.output, report)
    except (OSError, StampCertificateError, StampAuditError) as exc:
        parser.exit(2, f"STAMP AUDIT ERROR: {exc}\n")
    print(json.dumps({
        key: report[key] for key in (
            "files_found", "files_passed", "files_mismatched",
            "files_errored", "failures", "unique_detached_certificate_fingerprints",
        )
    }, ensure_ascii=False))
    if report["files_errored"] or report["files_mismatched"]:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
