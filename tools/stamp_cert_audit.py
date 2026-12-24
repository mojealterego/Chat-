#!/usr/bin/env python3
"""Verify detached Android stamp-cert-sha256 files against their split APK entries."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import stat
import zipfile
from pathlib import Path

EXPECTED_LENGTH = 32
HEX_PATTERN = re.compile(r"^[0-9a-f]{64}$")


class StampAuditError(ValueError):
    pass


def read_exact_stamp(path: Path) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise StampAuditError(f"Stamp input must be a regular non-symlink file: {path.name}")
    data = path.read_bytes()
    if len(data) != EXPECTED_LENGTH:
        raise StampAuditError(
            f"{path.name}: expected {EXPECTED_LENGTH} bytes, got {len(data)}"
        )
    return data


def embedded_stamp(apk_path: Path) -> bytes:
    if apk_path.is_symlink() or not apk_path.is_file():
        raise StampAuditError(f"APK must be a regular non-symlink file: {apk_path.name}")
    try:
        with zipfile.ZipFile(apk_path, "r") as archive:
            names = [entry for entry in archive.infolist() if entry.filename == "stamp-cert-sha256"]
            if len(names) != 1:
                raise StampAuditError(
                    f"{apk_path.name}: expected exactly one stamp-cert-sha256 entry, got {len(names)}"
                )
            info = names[0]
            if info.file_size != EXPECTED_LENGTH:
                raise StampAuditError(
                    f"{apk_path.name}: embedded stamp has invalid size {info.file_size}"
                )
            if (info.external_attr >> 16) & 0o170000 == stat.S_IFLNK:
                raise StampAuditError(f"{apk_path.name}: embedded stamp must not be a symlink")
            data = archive.read(info)
            if len(data) != EXPECTED_LENGTH:
                raise StampAuditError(f"{apk_path.name}: embedded stamp stream has invalid size")
            return data
    except zipfile.BadZipFile as exc:
        raise StampAuditError(f"{apk_path.name}: invalid ZIP/APK") from exc


def audit_directory(directory: Path, apk_directory: Path | None = None) -> dict:
    if directory.is_symlink() or not directory.is_dir():
        raise StampAuditError("Stamp directory must be a real directory, not a symlink")
    apk_root = apk_directory or directory
    if apk_root.is_symlink() or not apk_root.is_dir():
        raise StampAuditError("APK directory must be a real directory, not a symlink")

    paths = sorted(directory.glob("split_config.*-stamp-cert-sha256"))
    if not paths:
        raise StampAuditError("No split_config.*-stamp-cert-sha256 files found")

    seen_payloads: dict[str, list[str]] = {}
    records = []
    failures = []
    for path in paths:
        split_name = path.name.removeprefix("split_config.").removesuffix("-stamp-cert-sha256")
        apk_path = apk_root / f"split_config.{split_name}.apk"
        try:
            detached = read_exact_stamp(path)
            embedded = embedded_stamp(apk_path)
            detached_sha = hashlib.sha256(detached).hexdigest()
            embedded_sha = hashlib.sha256(embedded).hexdigest()
            match = detached == embedded
            record = {
                "file": path.name,
                "apk": apk_path.name,
                "length_bytes": len(detached),
                "certificate_fingerprint_hex": detached.hex(),
                "file_sha256": detached_sha,
                "embedded_file_sha256": embedded_sha,
                "matches_embedded": match,
                "status": "PASS" if match else "MISMATCH",
            }
            seen_payloads.setdefault(detached.hex(), []).append(path.name)
            if not match:
                failures.append(path.name)
        except (OSError, StampAuditError) as exc:
            record = {"file": path.name, "apk": apk_path.name, "status": "ERROR", "error": str(exc)}
            failures.append(path.name)
        records.append(record)

    fingerprints = sorted(seen_payloads)
    return {
        "schema_version": 1,
        "algorithm_for_file_hash": "SHA-256",
        "stamp_payload_bytes": EXPECTED_LENGTH,
        "files_found": len(paths),
        "files_passed": sum(record["status"] == "PASS" for record in records),
        "failures": failures,
        "unique_embedded_certificate_fingerprints": fingerprints,
        "duplicate_fingerprint_groups": [
            {"fingerprint": fingerprint, "files": names}
            for fingerprint, names in sorted(seen_payloads.items())
            if len(names) > 1
        ],
        "records": records,
        "security_boundary": (
            "This verifies that detached files match the stamp-cert-sha256 entries in the "
            "corresponding APK splits. It does not cryptographically validate the APK signer "
            "certificate or replace apksigner verification."
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stamps", type=Path, required=True)
    parser.add_argument("--apks", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = audit_directory(args.stamps, args.apks)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    temporary = args.output.with_name(args.output.name + ".tmp")
    temporary.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    os.replace(temporary, args.output)
    print(json.dumps({key: report[key] for key in ("files_found", "files_passed", "failures", "unique_embedded_certificate_fingerprints")}, ensure_ascii=False))
    return 0 if not report["failures"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
