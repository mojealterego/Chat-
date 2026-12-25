#!/usr/bin/env python3
"""Validate APK split stamp-certificate SHA-256 sidecar files without modifying them."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import tempfile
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


def inspect_sidecar(path: Path) -> dict[str, str | int]:
    try:
        info = path.lstat()
    except OSError as exc:
        raise StampCertificateError(f"Cannot stat {path}: {exc}") from exc
    if not stat.S_ISREG(info.st_mode):
        raise StampCertificateError(f"Not a regular file: {path}")
    if not SIDECAR_NAME.fullmatch(path.name):
        raise StampCertificateError(f"Unexpected sidecar filename: {path.name}")
    if info.st_size != DIGEST_BYTES:
        raise StampCertificateError(
            f"{path.name}: expected exactly {DIGEST_BYTES} bytes, got {info.st_size}"
        )

    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    if hasattr(os, "O_CLOEXEC"):
        flags |= os.O_CLOEXEC
    try:
        fd = os.open(path, flags)
        with os.fdopen(fd, "rb") as source:
            opened = os.fstat(source.fileno())
            if (
                not stat.S_ISREG(opened.st_mode)
                or (opened.st_dev, opened.st_ino) != (info.st_dev, info.st_ino)
            ):
                raise StampCertificateError(
                    f"{path.name}: file changed during validation"
                )
            payload = source.read(DIGEST_BYTES + 1)
    except OSError as exc:
        raise StampCertificateError(f"Cannot read {path}: {exc}") from exc

    if len(payload) != DIGEST_BYTES:
        raise StampCertificateError(
            f"{path.name}: digest length changed while reading"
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
    normalized = [Path(item) for item in paths]
    if not normalized:
        raise StampCertificateError(
            "At least one stamp-certificate sidecar is required"
        )
    if expected_count is not None and expected_count < 1:
        raise StampCertificateError("Expected sidecar count must be positive.")
    if expected_count is not None and len(normalized) != expected_count:
        raise StampCertificateError(
            f"Expected {expected_count} sidecars, received {len(normalized)}."
        )

    names = [path.name.casefold() for path in normalized]
    if len(names) != len(set(names)):
        raise StampCertificateError("Duplicate sidecar filenames were supplied")

    records = [inspect_sidecar(path) for path in normalized]
    digests = {record["digest_hex"] for record in records}
    if len(digests) != 1:
        raise StampCertificateError(
            "Split APK sidecars contain different certificate digests"
        )

    digest = next(iter(digests))
    if expected_digest is not None:
        if not HEX_256.fullmatch(expected_digest):
            raise StampCertificateError(
                "Expected digest must be exactly 64 hexadecimal characters"
            )
        if digest.casefold() != expected_digest.casefold():
            raise StampCertificateError(
                "Sidecar digest does not match the expected certificate digest"
            )

    return {
        "schema_version": 1,
        "algorithm": "SHA-256",
        "digest_bytes": DIGEST_BYTES,
        "certificate_digest_hex": digest,
        "sidecar_payload_sha256": records[0]["sidecar_sha256"],
        "split_count": len(records),
        "expected_split_count": expected_count,
        "split_count_matches_expected": (
            expected_count is None or len(records) == expected_count
        ),
        "all_split_digests_identical": True,
        "files": sorted(
            records, key=lambda record: str(record["file"]).casefold()
        ),
        "verification_scope": "sidecar-format-and-cross-split-consistency-only",
        "apk_signature_verified": False,
        "sidecars_modified": False,
    }


def write_report(path: Path, report: dict) -> None:
    parent = path.parent
    parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(
        prefix=".stamp-report-", suffix=".tmp", dir=parent
    )
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            json.dump(report, output, indent=2, ensure_ascii=False)
            output.write("\n")
            output.flush()
            os.fsync(output.fileno())
        os.replace(temporary, path)
    except Exception:
        try:
            os.unlink(temporary)
        except FileNotFoundError:
            pass
        raise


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
