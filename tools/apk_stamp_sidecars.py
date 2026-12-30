#!/usr/bin/env python3
"""Validate APK split stamp-certificate SHA-256 sidecar files without modifying them."""

from __future__ import annotations

import argparse
import errno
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
MAX_INDEX_BYTES = 256 * 1024
LANGUAGE_SPLITS = frozenset("ar de en es et fi fr hi hu in it iw ja ko ms nl pl pt ru sv th tr uk vi zh".split())
DENSITY_SPLITS = frozenset("ldpi mdpi hdpi tvdpi xhdpi xxhdpi xxxhdpi".split())
ABI_SPLITS = frozenset("arm64_v8a armeabi_v7a x86 x86_64".split())


class StampCertificateError(ValueError):
    """Raised when a stamp-certificate sidecar is malformed or inconsistent."""


def _require_secure_dir_fd() -> None:
    supported = (
        os.name == "posix"
        and hasattr(os, "O_NOFOLLOW")
        and hasattr(os, "O_DIRECTORY")
        and os.open in os.supports_dir_fd
        and os.stat in os.supports_dir_fd
        and os.listdir in os.supports_fd
        and os.mkdir in os.supports_dir_fd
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
            except OSError as exc:
                if exc.errno in (errno.ENOTDIR, errno.ELOOP):
                    raise StampCertificateError("Unsafe directory component") from exc
                raise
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
    if not name or name in (".", "..") or "/" in name or "\\" in name:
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

def _reject_duplicate_json_keys(pairs: list[tuple[str, object]]) -> dict:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise StampCertificateError(f"Duplicate JSON object key: {key}")
        result[key] = value
    return result


def _reject_json_constant(value: str) -> None:
    raise StampCertificateError(f"Non-standard JSON numeric constant is not allowed: {value}")


def _require_exact_int(value: object, label: str, minimum: int = 0) -> int:
    if type(value) is not int or value < minimum:
        raise StampCertificateError(f"{label} must be an integer >= {minimum}.")
    return value


def validate_indexed_sidecars(directory: Path, expected_count: int = 36) -> dict:
    """Strictly validate the committed index and all payloads through one pinned directory fd."""
    if type(expected_count) is not int or expected_count < 1:
        raise StampCertificateError("Expected sidecar count must be a positive integer.")
    directory = Path(os.path.abspath(os.fspath(directory)))
    directory_fd = _open_directory_chain(directory)
    try:
        try:
            raw = _read_regular_at(directory_fd, "index.json", MAX_INDEX_BYTES)
            index = json.loads(raw.decode("utf-8", errors="strict"),
                               object_pairs_hook=_reject_duplicate_json_keys,
                               parse_constant=_reject_json_constant)
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise StampCertificateError("Sidecar index is not valid strict UTF-8 JSON.") from exc
        if not isinstance(index, dict):
            raise StampCertificateError("Sidecar index root must be an object.")
        required = {"schema_version", "artifact_type", "directory", "sidecar_count",
                    "sidecar_size_bytes", "certificate_digest_hex", "sidecar_payload_sha256",
                    "all_sidecar_payloads_byte_identical", "distinct_payload_values", "files",
                    "batches", "verification", "scope_note", "split_dimensions"}
        if set(index) != required:
            missing = sorted(required - set(index))
            extra = sorted(set(index) - required)
            raise StampCertificateError(
                f"Sidecar index schema mismatch (missing={missing}, extra={extra})."
            )
        if _require_exact_int(index["schema_version"], "schema_version", 1) != 1:
            raise StampCertificateError("Unsupported sidecar index schema.")
        if index["artifact_type"] != "APK split stamp-certificate SHA-256 sidecars" or index["directory"] != "apkm/stamp-sidecars/":
            raise StampCertificateError("Unexpected sidecar artifact type or canonical directory.")
        if _require_exact_int(index["sidecar_count"], "sidecar_count", 1) != expected_count:
            raise StampCertificateError(f"Expected exactly {expected_count} indexed sidecars.")
        if _require_exact_int(index["sidecar_size_bytes"], "sidecar_size_bytes", 1) != DIGEST_BYTES:
            raise StampCertificateError("Index sidecar size does not match the 32-byte contract.")
        if _require_exact_int(index["distinct_payload_values"], "distinct_payload_values", 1) != 1 or index["all_sidecar_payloads_byte_identical"] is not True:
            raise StampCertificateError("Index must assert one byte-identical payload.")
        digest, payload_sha = index["certificate_digest_hex"], index["sidecar_payload_sha256"]
        if not isinstance(digest, str) or not HEX_256.fullmatch(digest):
            raise StampCertificateError("Invalid embedded certificate digest in index.")
        if not isinstance(payload_sha, str) or not HEX_256.fullmatch(payload_sha):
            raise StampCertificateError("Invalid payload SHA-256 in index.")
        if not isinstance(index["scope_note"], str) or not index["scope_note"].strip():
            raise StampCertificateError("Index scope note must not be empty.")

        files = index["files"]
        if not isinstance(files, list) or len(files) != expected_count or any(
            not isinstance(name, str) or not SIDECAR_NAME.fullmatch(name) for name in files
        ):
            raise StampCertificateError("Index file list has an invalid shape or filename.")
        if len({name.casefold() for name in files}) != len(files):
            raise StampCertificateError("Index contains case-insensitive duplicate filenames.")
        file_set = set(files)
        batches = index["batches"]
        if not isinstance(batches, list) or not batches:
            raise StampCertificateError("Index batches must be a non-empty list.")
        batch_files = []
        for number, batch in enumerate(batches, 1):
            if not isinstance(batch, dict) or set(batch) != {"source", "file_count", "files"}:
                raise StampCertificateError(f"Batch {number} has an invalid schema.")
            if not isinstance(batch["source"], str) or not batch["source"].strip():
                raise StampCertificateError(f"Batch {number} has no source label.")
            count = _require_exact_int(batch["file_count"], f"batch[{number}].file_count", 1)
            names = batch["files"]
            if not isinstance(names, list) or len(names) != count or any(
                not isinstance(name, str) or name not in file_set for name in names
            ):
                raise StampCertificateError(f"Batch {number} has an invalid file inventory.")
            batch_files.extend(names)
        if len(batch_files) != expected_count or len(set(batch_files)) != expected_count or set(batch_files) != file_set:
            raise StampCertificateError("Batches must partition the indexed inventory exactly once.")

        verification = index["verification"]
        verification_keys = {"sidecar_format_and_cross_split_consistency", "expected_count",
                             "apk_signature_verified", "signer_identity_verified"}
        if not isinstance(verification, dict) or set(verification) != verification_keys:
            raise StampCertificateError("Index verification block has an invalid schema.")
        if verification["sidecar_format_and_cross_split_consistency"] is not True:
            raise StampCertificateError("Index does not assert sidecar consistency verification.")
        if _require_exact_int(verification["expected_count"], "verification.expected_count", 1) != expected_count:
            raise StampCertificateError("Verification count differs from the inventory.")
        if verification["apk_signature_verified"] is not False or verification["signer_identity_verified"] is not False:
            raise StampCertificateError("Sidecar index cannot claim APK signature or signer verification.")

        dimensions = index["split_dimensions"]
        keys = {"language_splits", "density_splits", "abi_splits"}
        if not isinstance(dimensions, dict) or set(dimensions) != keys:
            raise StampCertificateError("Split dimension block has an invalid schema.")
        partition = []
        for key in ("language_splits", "density_splits", "abi_splits"):
            values = dimensions[key]
            if not isinstance(values, list) or any(not isinstance(value, str) for value in values):
                raise StampCertificateError(f"{key} must be a list of filenames.")
            if len(values) != len(set(values)) or any(value not in file_set for value in values):
                raise StampCertificateError(f"{key} contains duplicates or unknown filenames.")
            partition.extend(values)
        if len(partition) != expected_count or len(set(partition)) != expected_count or set(partition) != file_set:
            raise StampCertificateError("Split dimensions must partition the inventory exactly once.")
        expected = {
            "language_splits": {f"split_config.{item}{SIDECAR_SUFFIX}" for item in LANGUAGE_SPLITS},
            "density_splits": {f"split_config.{item}{SIDECAR_SUFFIX}" for item in DENSITY_SPLITS},
            "abi_splits": {f"split_config.{item}{SIDECAR_SUFFIX}" for item in ABI_SPLITS},
        }
        if any(set(dimensions[key]) != names for key, names in expected.items()):
            raise StampCertificateError("Split dimensions do not match supported qualifiers.")

        actual = [name for name in os.listdir(directory_fd) if name.casefold().endswith(SIDECAR_SUFFIX)]
        if len(actual) != len({name.casefold() for name in actual}) or set(actual) != file_set:
            raise StampCertificateError("On-disk sidecar names do not exactly match the index.")
        payloads = set()
        for filename in files:
            payload = _read_regular_at(directory_fd, filename, DIGEST_BYTES)
            if len(payload) != DIGEST_BYTES or payload.hex() != digest.casefold():
                raise StampCertificateError(f"{filename} does not contain the indexed 32-byte digest.")
            if hashlib.sha256(payload).hexdigest() != payload_sha.casefold():
                raise StampCertificateError(f"{filename} payload SHA-256 does not match the index.")
            payloads.add(payload)
        if len(payloads) != 1:
            raise StampCertificateError("Sidecar payloads must be byte-identical.")
        return {"sidecar_count": len(files), "sidecar_size_bytes": DIGEST_BYTES,
                "certificate_digest_hex": digest.casefold(), "sidecar_payload_sha256": payload_sha.casefold(),
                "distinct_payload_values": len(payloads), "batch_count": len(batches),
                "split_dimension_counts": {key: len(value) for key, value in dimensions.items()},
                "validated": True}
    finally:
        os.close(directory_fd)


def _write_all(fd: int, payload: bytes) -> None:
    view = memoryview(payload)
    while view:
        written = os.write(fd, view)
        if written <= 0:
            raise OSError("Short write while writing report.")
        view = view[written:]


def atomic_write_bytes(path: Path, payload: bytes) -> None:
    """Atomically replace a report through a pinned no-follow parent directory."""
    if not isinstance(payload, bytes):
        raise StampCertificateError("Report payload must be bytes.")
    absolute = Path(os.path.abspath(os.fspath(path)))
    if not absolute.name or absolute.name in ("", ".", ".."):
        raise StampCertificateError("A report filename is required.")
    parent_fd = _open_directory_chain(absolute.parent, create=True)
    temporary_name = f".chatplus-report-{secrets.token_hex(16)}.tmp"
    descriptor: int | None = None
    try:
        descriptor = os.open(
            temporary_name,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW | getattr(os, "O_CLOEXEC", 0),
            0o600,
            dir_fd=parent_fd,
        )
        _write_all(descriptor, payload)
        os.fsync(descriptor)
        os.close(descriptor)
        descriptor = None
        os.replace(temporary_name, absolute.name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
        os.fsync(parent_fd)
    except OSError as exc:
        try:
            os.unlink(temporary_name, dir_fd=parent_fd)
        except OSError:
            pass
        raise StampCertificateError(f"Cannot atomically write report {absolute}: {exc}") from exc
    finally:
        if descriptor is not None:
            os.close(descriptor)
        os.close(parent_fd)


def write_report(path: Path, report: dict) -> None:
    """Atomically write a private JSON report with strict finite-number handling."""
    try:
        rendered = (json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n").encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise StampCertificateError(f"Report is not JSON serializable: {exc}") from exc
    atomic_write_bytes(path, rendered)


def write_report_text(path: Path, content: str) -> None:
    """Atomically write a private UTF-8 text report."""
    if not isinstance(content, str):
        raise StampCertificateError("Text report content must be a string.")
    try:
        payload = content.encode("utf-8", errors="strict")
    except UnicodeEncodeError as exc:
        raise StampCertificateError("Text report contains invalid Unicode.") from exc
    atomic_write_bytes(path, payload)

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "sidecars", nargs="*", help="split_config.*-stamp-cert-sha256 files"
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
    parser.add_argument("--index-dir", type=Path, help="Validate a complete indexed inventory directory")
    args = parser.parse_args()
    if args.index_dir is not None:
        if args.sidecars:
            parser.error("Use either positional sidecar paths or --index-dir, not both.")
        report = validate_indexed_sidecars(args.index_dir, 36 if args.expected_count is None else args.expected_count)
    else:
        if not args.sidecars:
            parser.error("Provide sidecar paths or --index-dir.")
        report = validate_sidecars(args.sidecars, args.expected_digest, args.expected_count)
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
