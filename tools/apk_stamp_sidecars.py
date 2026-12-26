#!/usr/bin/env python3
"""Validate APK split stamp-certificate SHA-256 sidecar files without modifying them."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import secrets
from pathlib import Path
from typing import Iterable

SIDECAR_SUFFIX = "-stamp-cert-sha256"
SIDECAR_NAME = re.compile(
    r"^split_config\.[a-z0-9][a-z0-9._-]*-stamp-cert-sha256$",
    re.IGNORECASE,
)
DIGEST_BYTES = 32
HEX_256 = re.compile(r"^[0-9a-fA-F]{64}$")


class StampCertificateError(ValueError):
    """Raised when a stamp-certificate sidecar is malformed or inconsistent."""


def _require_secure_dir_fd() -> None:
    supported = (
        os.name == "posix"
        and hasattr(os, "O_NOFOLLOW")
        and hasattr(os, "O_DIRECTORY")
        and os.open in os.supports_dir_fd
        and os.stat in os.supports_dir_fd
    )
    if not supported:
        raise StampCertificateError(
            "Secure POSIX dir_fd/O_NOFOLLOW support is required; refusing an unsafe fallback."
        )


def _open_directory_chain(path: Path, *, create: bool = False) -> int:
    _require_secure_dir_fd()
    absolute = Path(os.path.abspath(os.fspath(path)))
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0)
    descriptor = os.open(os.sep, flags)
    try:
        for component in absolute.parts[1:]:
            try:
                child = os.open(component, flags, dir_fd=descriptor)
            except FileNotFoundError:
                if not create:
                    raise
                os.mkdir(component, 0o700, dir_fd=descriptor)
                child = os.open(component, flags, dir_fd=descriptor)
            if not stat.S_ISDIR(os.fstat(child).st_mode):
                os.close(child)
                raise StampCertificateError(f"Path component is not a directory: {component}")
            os.close(descriptor)
            descriptor = child
        return descriptor
    except Exception:
        os.close(descriptor)
        raise


def _read_regular_at(directory_fd: int, name: str, limit: int) -> bytes:
    if type(limit) is not int or limit < 1:
        raise StampCertificateError("Read limit must be a positive integer.")
    if not name or name in (".", "..") or "/" in name or "\\\\" in name:
        raise StampCertificateError("Expected a single safe filename component.")
    try:
        before = os.stat(name, dir_fd=directory_fd, follow_symlinks=False)
        if not stat.S_ISREG(before.st_mode) or before.st_size > limit:
            raise StampCertificateError(f"Not a permitted regular file: {name}")
        descriptor = os.open(
            name, os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0),
            dir_fd=directory_fd,
        )
        try:
            opened = os.fstat(descriptor)
            if not stat.S_ISREG(opened.st_mode) or (before.st_dev, before.st_ino) != (opened.st_dev, opened.st_ino):
                raise StampCertificateError(f"File changed during secure open: {name}")
            payload = bytearray()
            while len(payload) <= limit:
                chunk = os.read(descriptor, min(65536, limit + 1 - len(payload)))
                if not chunk:
                    break
                payload.extend(chunk)
            after = os.fstat(descriptor)
            state_before = (opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns, opened.st_ctime_ns)
            state_after = (after.st_dev, after.st_ino, after.st_size, after.st_mtime_ns, after.st_ctime_ns)
            if state_before != state_after:
                raise StampCertificateError(f"File changed while being read: {name}")
            if len(payload) > limit:
                raise StampCertificateError(f"File exceeds the permitted size: {name}")
            return bytes(payload)
        finally:
            os.close(descriptor)
    except OSError as exc:
        raise StampCertificateError(f"Cannot securely read {name}: {exc}") from exc


def _read_regular_path(path: Path, limit: int) -> bytes:
    absolute = Path(os.path.abspath(os.fspath(path)))
    if not absolute.name:
        raise StampCertificateError("A regular file path is required.")
    parent_fd = _open_directory_chain(absolute.parent)
    try:
        return _read_regular_at(parent_fd, absolute.name, limit)
    finally:
        os.close(parent_fd)


def inspect_sidecar(path: Path) -> dict[str, str | int]:
    path = Path(path)
    if not SIDECAR_NAME.fullmatch(path.name):
        raise StampCertificateError(f"Unexpected sidecar filename: {path.name}")
    payload = _read_regular_path(path, DIGEST_BYTES)
    if len(payload) != DIGEST_BYTES:
        raise StampCertificateError(
            f"{path.name}: expected exactly {DIGEST_BYTES} bytes, got {len(payload)}"
        )
    return {
        "file": path.name,
        "digest_hex": payload.hex(),
        "sidecar_sha256": hashlib.sha256(payload).hexdigest(),
        "size_bytes": len(payload),
    }

def validate_sidecars(
    paths: Iterable[str | Path],
    expected_digest: str | None = None,
    expected_count: int | None = None,
) -> dict:
    if isinstance(paths, (str, bytes, Path)):
        raise StampCertificateError("Sidecars must be an iterable of paths, not a single path.")
    try:
        normalized = [Path(item) for item in paths]
    except (TypeError, ValueError, OSError) as exc:
        raise StampCertificateError("Sidecar path collection is invalid.") from exc
    if not normalized:
        raise StampCertificateError("At least one stamp-certificate sidecar is required.")
    if expected_count is not None and (type(expected_count) is not int or expected_count < 1):
        raise StampCertificateError("Expected sidecar count must be a positive integer.")
    if expected_count is not None and len(normalized) != expected_count:
        raise StampCertificateError(f"Expected {expected_count} sidecars, received {len(normalized)}.")
    if expected_digest is not None and (
        not isinstance(expected_digest, str) or not HEX_256.fullmatch(expected_digest)
    ):
        raise StampCertificateError("Expected digest must be exactly 64 hexadecimal characters.")

    names = [path.name.casefold() for path in normalized]
    if len(names) != len(set(names)):
        raise StampCertificateError("Duplicate sidecar filenames were supplied.")
    records = [inspect_sidecar(path) for path in normalized]
    digests = {record["digest_hex"] for record in records}
    hashes = {record["sidecar_sha256"] for record in records}
    if len(digests) != 1 or len(hashes) != 1:
        raise StampCertificateError("Split APK sidecars contain different certificate digests.")
    digest = next(iter(digests))
    if expected_digest is not None and digest.casefold() != expected_digest.casefold():
        raise StampCertificateError("Sidecar digest does not match the expected certificate digest.")
    return {
        "schema_version": 1,
        "algorithm": "SHA-256",
        "digest_bytes": DIGEST_BYTES,
        "certificate_digest_hex": digest,
        "sidecar_payload_sha256": next(iter(hashes)),
        "split_count": len(records),
        "expected_split_count": expected_count,
        "split_count_matches_expected": expected_count is None or len(records) == expected_count,
        "all_split_digests_identical": True,
        "files": sorted(records, key=lambda record: str(record["file"]).casefold()),
        "verification_scope": "sidecar-format-and-cross-split-consistency-only",
        "apk_signature_verified": False,
        "signer_identity_verified": False,
        "sidecars_modified": False,
    }

def _write_all(fd: int, payload: bytes) -> None:
    view = memoryview(payload)
    while view:
        count = os.write(fd, view)
        if count <= 0:
            raise OSError("Short write while writing report.")
        view = view[count:]


def write_report(path: Path, report: dict) -> None:
    """Atomically write a private JSON report without following parent symlinks."""
    absolute = Path(os.path.abspath(os.fspath(path)))
    if not absolute.name:
        raise StampCertificateError("A report filename is required.")
    parent_fd = _open_directory_chain(absolute.parent, create=True)
    temporary = f".stamp-report-{secrets.token_hex(12)}.tmp"
    descriptor: int | None = None
    try:
        descriptor = os.open(
            temporary,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0),
            0o600,
            dir_fd=parent_fd,
        )
        rendered = (json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
        _write_all(descriptor, rendered)
        os.fsync(descriptor)
        os.close(descriptor)
        descriptor = None
        os.replace(temporary, absolute.name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
        os.fsync(parent_fd)
    except (OSError, TypeError, ValueError) as exc:
        try:
            os.unlink(temporary, dir_fd=parent_fd)
        except OSError:
            pass
        if isinstance(exc, StampCertificateError):
            raise
        raise StampCertificateError(f"Cannot atomically write report {absolute}: {exc}") from exc
    finally:
        if descriptor is not None:
            os.close(descriptor)
        os.close(parent_fd)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "sidecars", nargs="+", help="split_config.*-stamp-cert-sha256 files"
    )
    parser.add_argument(
        "--expected-digest",
        help="Expected 64-character certificate digest in hex",
    )
    parser.add_argument(
        "--expected-count",
        type=int,
        help="Require exactly this number of sidecars",
    )
    parser.add_argument("--report", type=Path, help="Write a JSON report")
    args = parser.parse_args()
    report = validate_sidecars(
        args.sidecars, args.expected_digest, args.expected_count
    )
    rendered = json.dumps(report, indent=2, ensure_ascii=False)
    if args.report:
        write_report(args.report, report)
    else:
        print(rendered)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, StampCertificateError) as error:
        raise SystemExit(f"APK stamp sidecar validation failed: {error}")
