#!/usr/bin/env python3
"""Read-only, defensive inspection of Android locale/density APK splits."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import stat
import struct
import zipfile
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from typing import Any

try:
    from .apkm_audit import AuditError, parse_binary_manifest, _signing_block
    from .apk_stamp_sidecars import StampCertificateError, _open_directory_chain, _read_regular_at, write_report, write_report_text
except ImportError:
    from apkm_audit import AuditError, parse_binary_manifest, _signing_block
    from apk_stamp_sidecars import StampCertificateError, _open_directory_chain, _read_regular_at, write_report, write_report_text

DENSITIES = {"ldpi", "mdpi", "tvdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"}
ABIS = {"armeabi-v7a", "arm64-v8a", "x86", "x86_64", "riscv64"}
RASTER_EXTENSIONS = {".png", ".webp", ".jpg", ".jpeg", ".avif"}
MAX_APK_BYTES = 100 * 1024 * 1024
MAX_ENTRY_BYTES = 100 * 1024 * 1024
MAX_TOTAL_BYTES = 500 * 1024 * 1024
MAX_IMAGE_BYTES = 40 * 1024 * 1024
MAX_IMAGE_PIXELS = 40_000_000
MAX_COMPRESSION_RATIO = 250.0
MAX_ZIP_ENTRIES = 25_000
MAX_MANIFEST_BYTES = 16 * 1024 * 1024
MAX_BATCH_APKS = 256


def _read_apk_file_no_follow(path: Path) -> bytes:
    """Read an APK through pinned, no-follow directory descriptors."""
    path = Path(path)
    if not path.name or path.name in (".", ".."):
        raise AuditError("APK path must identify a regular file.")
    try:
        parent_fd = _open_directory_chain(path.parent)
    except (OSError, StampCertificateError) as exc:
        raise AuditError(str(exc)) from exc
    try:
        try:
            payload = _read_regular_at(parent_fd, path.name, MAX_APK_BYTES)
        except StampCertificateError as exc:
            raise AuditError(str(exc)) from exc
    finally:
        os.close(parent_fd)
    if not payload:
        raise AuditError("APK file is empty.")
    return payload


def _safe_markdown_cell(value: object) -> str:
    rendered = str(value)
    return rendered.replace("\\", "\\\\").replace("|", "\\|").replace("\r", " ").replace("\n", " ")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def classify_split(split_name: str | None) -> tuple[str, str | None]:
    if not split_name:
        return "unknown", None
    if not split_name.startswith("config."):
        return ("base", None) if split_name == "base" else ("other", None)
    qualifier = split_name.removeprefix("config.")
    if qualifier in DENSITIES:
        return "density", qualifier
    if qualifier in ABIS:
        return "abi", qualifier
    # Manifest split IDs use underscores for ABI names; lib/ paths use hyphens.
    normalized_abi = qualifier.replace("_", "-")
    if normalized_abi in ABIS:
        return "abi", normalized_abi
    if len(qualifier) in (2, 3) and qualifier.isalpha():
        return "locale", qualifier.lower()
    if qualifier.lower().startswith("b+"):
        return "locale", qualifier.lower()
    if "-r" in qualifier and qualifier.split("-r", 1)[0].isalpha():
        return "locale", qualifier.lower()
    return "configuration", qualifier


def manifest_metadata(data: bytes) -> dict[str, Any]:
    grouped: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for tag, attrs in parse_binary_manifest(data):
        grouped[tag].append(attrs)
    if len(grouped.get("manifest", [])) != 1:
        raise AuditError("AndroidManifest.xml must contain exactly one manifest root element")
    root = grouped["manifest"][0]
    sdk = (grouped.get("uses-sdk") or [{}])[0]
    app = (grouped.get("application") or [{}])[0]
    return {
        "package": root.get("package"),
        "split": root.get("split"),
        "version_code": root.get("versionCode"),
        "min_sdk": sdk.get("minSdkVersion"),
        "has_code": app.get("hasCode"),
    }


def image_metadata(name: str, data: bytes) -> dict[str, Any]:
    try:
        from PIL import Image
    except ImportError:
        return {"path": name, "sha256": sha256_bytes(data), "validation": "not_run_pillow_missing"}
    from io import BytesIO

    with Image.open(BytesIO(data)) as image:
        if image.width <= 0 or image.height <= 0 or image.width * image.height > MAX_IMAGE_PIXELS:
            raise ValueError(f"unsafe image dimensions for {name}: {image.width}x{image.height}")
        image.load()
        return {
            "path": name,
            "sha256": sha256_bytes(data),
            "format": image.format,
            "width": image.width,
            "height": image.height,
            "mode": image.mode,
            "validation": "decoded",
        }


def audit_resource_apk(path: Path) -> dict[str, Any]:
    path = Path(path)
    result: dict[str, Any] = {
        "filename": path.name, "size_bytes": 0, "sha256": None, "status": "PASS",
        "metadata": {}, "classification": "unknown", "qualifier": None,
        "zip": {"entry_count": 0, "uncompressed_bytes": 0, "crc": "not_checked"},
        "resource_table": None, "file_extensions": {}, "resource_directories": {},
        "images": [], "duplicate_payload_groups": [], "findings": [],
    }

    def finding(level: str, code: str, message: str) -> None:
        result["findings"].append({"level": level, "code": code, "message": message})
        if level == "ERROR":
            result["status"] = "ERROR"
        elif level == "WARN" and result["status"] == "PASS":
            result["status"] = "WARN"

    try:
        raw = _read_apk_file_no_follow(path)
    except AuditError as exc:
        finding("ERROR", "apk_open_failed", str(exc))
        return result

    size = len(raw)
    result["size_bytes"] = size
    result["sha256"] = sha256_bytes(raw)
    if size > MAX_APK_BYTES:
        finding("ERROR", "apk_size_invalid", f"APK size {size} exceeds the allowed bound.")
        return result

    try:
        with zipfile.ZipFile(io.BytesIO(raw), "r") as archive:
            infos = archive.infolist()
            names = [entry.filename for entry in infos]
            result["zip"]["entry_count"] = len(infos)
            if len(infos) > MAX_ZIP_ENTRIES:
                finding("ERROR", "zip_entry_count_limit",
                        f"ZIP contains {len(infos)} entries; limit is {MAX_ZIP_ENTRIES}.")
                return result

            duplicate_names = {name for name, count in Counter(names).items() if count > 1}
            if duplicate_names:
                finding("ERROR", "duplicate_zip_paths",
                        f"Duplicate ZIP paths: {sorted(duplicate_names)[:8]}")
            unsafe_names: set[str] = set()
            info_by_name = {}
            for entry in infos:
                info_by_name.setdefault(entry.filename, entry)

            extensions: Counter[str] = Counter()
            directories: Counter[str] = Counter()
            payload_hashes: dict[str, list[str]] = defaultdict(list)
            total = sum(max(0, info.file_size) for info in infos)
            per_entry_safe = all(
                info.file_size >= 0 and info.compress_size >= 0
                and info.file_size <= MAX_ENTRY_BYTES
                and (info.compress_size > 0 or info.file_size == 0)
                and not (info.flag_bits & 0x1)
                for info in infos
            )
            expansion_safe = total <= MAX_TOTAL_BYTES and per_entry_safe
            result["zip"]["uncompressed_bytes"] = total
            if total > MAX_TOTAL_BYTES:
                finding("ERROR", "archive_expansion_limit",
                        "Uncompressed archive exceeds safety limit; content decoding skipped.")
            if not per_entry_safe:
                finding("ERROR", "entry_size_limit",
                        "At least one ZIP entry has an invalid or excessive size; content decoding skipped.")

            for info in infos:
                name = info.filename
                raw_parts = name.split("/")
                parts = raw_parts[:-1] if info.is_dir() and raw_parts[-1] == "" else raw_parts
                member = PurePosixPath(name)
                unsafe = (
                    not name
                    or name.startswith("/")
                    or "\\" in name
                    or "\x00" in name
                    or ":" in (parts[0] if parts else "")
                    or any(part in ("", ".", "..") for part in parts)
                    or member.is_absolute()
                )
                if unsafe:
                    unsafe_names.add(name)
                    finding("ERROR", "unsafe_zip_path", f"Unsafe ZIP path: {name}")
                unix_mode = (info.external_attr >> 16) & 0xFFFF
                if stat.S_ISLNK(unix_mode):
                    unsafe_names.add(name)
                    finding("ERROR", "zip_symlink_entry", f"Symbolic-link ZIP entry is not accepted: {name}")
                if info.flag_bits & 0x1:
                    unsafe_names.add(name)
                    finding("ERROR", "encrypted_entry", f"Encrypted ZIP entry: {name}")
                entry_safe = (
                    not unsafe and not stat.S_ISLNK(unix_mode)
                    and not (info.flag_bits & 0x1)
                    and info.file_size >= 0 and info.compress_size >= 0
                    and info.file_size <= MAX_ENTRY_BYTES
                    and (info.compress_size > 0 or info.file_size == 0)
                    and name not in duplicate_names
                )
                if info.file_size < 0 or info.compress_size < 0 or info.file_size > MAX_ENTRY_BYTES:
                    finding("ERROR", "entry_size_limit", f"Entry size is invalid or exceeds limit: {name}")
                if info.compress_size == 0 and info.file_size > 0:
                    finding("ERROR", "invalid_compressed_size", f"Invalid compressed size: {name}")
                elif info.compress_size > 0 and info.file_size / info.compress_size > MAX_COMPRESSION_RATIO:
                    finding("WARN", "high_compression_ratio", f"Unusual compression ratio: {name}")
                suffix = member.suffix.lower() or "[none]"
                extensions[suffix] += 1
                if name.startswith("res/") and len(parts) >= 2:
                    directories["/".join(parts[:2])] += 1
                if suffix in RASTER_EXTENSIONS and info.file_size > MAX_IMAGE_BYTES:
                    finding("ERROR", "image_size_limit", f"Raster entry exceeds size limit: {name}")
                elif suffix in RASTER_EXTENSIONS and expansion_safe and entry_safe and info.file_size <= MAX_IMAGE_BYTES:
                    image_bytes = archive.read(info)
                    image = image_metadata(name, image_bytes)
                    result["images"].append(image)
                    payload_hashes[image["sha256"]].append(name)
                    if image["validation"] != "decoded":
                        finding("WARN", "image_validation_unavailable",
                                "Pillow unavailable; raster bytes inventoried but not decoded.")
                elif suffix in RASTER_EXTENSIONS and not expansion_safe:
                    finding("WARN", "image_decode_skipped_expansion_limit",
                            f"Image decoding skipped because archive expansion is outside limits: {name}")

            result["file_extensions"] = dict(sorted(extensions.items()))
            result["resource_directories"] = dict(sorted(directories.items()))
            if expansion_safe:
                bad_entry = archive.testzip()
                if bad_entry:
                    result["zip"]["crc"] = "failed"
                    finding("ERROR", "zip_crc_failure", f"CRC failure in {bad_entry}")
                else:
                    result["zip"]["crc"] = "ok"
            else:
                result["zip"]["crc"] = "not_checked_expansion_limit"

            manifest_info = info_by_name.get("AndroidManifest.xml")
            if manifest_info is None:
                finding("ERROR", "manifest_missing", "AndroidManifest.xml missing.")
            elif "AndroidManifest.xml" in duplicate_names:
                finding("ERROR", "manifest_duplicate", "Duplicate AndroidManifest.xml entries make manifest identity ambiguous.")
            elif "AndroidManifest.xml" in unsafe_names:
                finding("ERROR", "manifest_entry_unsafe", "AndroidManifest.xml is not a safe, unencrypted regular ZIP entry.")
            elif manifest_info.file_size > MAX_MANIFEST_BYTES:
                finding("ERROR", "manifest_size_limit", "AndroidManifest.xml exceeds the parsing size limit.")
            elif not expansion_safe:
                finding("WARN", "manifest_parse_skipped_expansion_limit",
                        "Manifest parsing skipped because archive expansion is outside limits.")
            else:
                meta = manifest_metadata(archive.read(manifest_info))
                result["metadata"] = meta
                if path.name == "base.apk" and not meta.get("split"):
                    result["classification"], result["qualifier"] = "base", None
                else:
                    result["classification"], result["qualifier"] = classify_split(meta.get("split"))
                if not meta.get("package") or meta.get("version_code") is None:
                    finding("ERROR", "manifest_identity_missing", "Package or versionCode missing.")
                if path.name.startswith("split_config."):
                    expected_split = f"config.{path.stem.removeprefix('split_config.')}"
                    if meta.get("split") != expected_split:
                        finding("WARN", "split_filename_mismatch",
                                f"Filename implies {expected_split}; manifest contains {meta.get('split')}.")

            table = info_by_name.get("resources.arsc")
            if table is not None and "resources.arsc" in duplicate_names:
                finding("ERROR", "resource_table_duplicate", "Duplicate resources.arsc entries make resource table metadata ambiguous.")
            elif table is not None and "resources.arsc" in unsafe_names:
                finding("ERROR", "resource_table_unsafe", "resources.arsc is not a safe, unencrypted regular ZIP entry.")
            elif table is not None:
                result["resource_table"] = {
                    "size_bytes": table.file_size,
                    "compressed_bytes": table.compress_size,
                    "zip_method": "stored" if table.compress_type == zipfile.ZIP_STORED else "compressed",
                }
            elif result["classification"] not in {"abi", "base"}:
                finding("WARN", "resource_table_missing",
                        "resources.arsc absent from a resource configuration split.")

            stamp_info = info_by_name.get("stamp-cert-sha256")
            if stamp_info is None:
                finding("WARN", "stamp_fingerprint_unavailable", "stamp-cert-sha256 is missing.")
            elif "stamp-cert-sha256" in duplicate_names:
                finding("ERROR", "stamp_entry_duplicate", "Duplicate stamp-cert-sha256 entries are ambiguous.")
            elif "stamp-cert-sha256" in unsafe_names:
                finding("ERROR", "stamp_entry_unsafe", "stamp-cert-sha256 is not a safe, unencrypted regular ZIP entry.")
            elif stamp_info.file_size != 32:
                finding("WARN", "stamp_fingerprint_unavailable",
                        "stamp-cert-sha256 is not exactly 32 bytes; payload was not read.")
            elif not expansion_safe:
                finding("WARN", "stamp_read_skipped_expansion_limit",
                        "Stamp payload read skipped because archive expansion is outside limits.")
            else:
                result["metadata"]["stamp_cert_sha256"] = archive.read(stamp_info).hex()

            present, block_size = _signing_block(raw, archive.start_dir)
            result["metadata"]["signing_block_present"] = present
            result["metadata"]["signing_block_bytes"] = block_size
            if not present:
                finding("WARN", "signing_block_not_detected", "APK signing block not detected.")

            result["duplicate_payload_groups"] = [
                paths for paths in payload_hashes.values() if len(paths) > 1
            ]
            if result["duplicate_payload_groups"]:
                finding("INFO", "duplicate_image_payloads",
                        f"{len(result['duplicate_payload_groups'])} identical raster payload group(s); not removed.")
    except (OSError, zipfile.BadZipFile, RuntimeError, ValueError, UnicodeError,
            IndexError, KeyError, struct.error, AuditError, StampCertificateError) as exc:
        finding("ERROR", "apk_read_error", str(exc))
    return result

def audit_batch(paths: list[Path]) -> dict[str, Any]:
    normalized_paths = [Path(path) for path in paths]
    if not normalized_paths or len(normalized_paths) > MAX_BATCH_APKS:
        reason = "empty_apk_batch" if not normalized_paths else "apk_batch_limit"
        message = "At least one APK path is required." if not normalized_paths else f"APK batch exceeds the {MAX_BATCH_APKS}-file limit."
        return {
            "schema_version": 1,
            "summary": {
                "file_count": 0, "files_pass": 0, "files_warn": 0, "files_error": 0,
                "packages": [], "version_codes": [], "signing_stamp_count": 0,
                "locale_splits": [], "density_splits": [], "abi_splits": [],
                "batch_status": "INCOMPLETE",
            },
            "group_findings": [{
                "level": "ERROR", "code": reason,
                "message": message,
            }],
            "files": [],
        }
    files = [audit_resource_apk(path) for path in normalized_paths]
    input_names = [path.name.casefold() for path in normalized_paths]
    group_input_duplicates = len(input_names) != len(set(input_names))
    packages = sorted({f["metadata"].get("package") for f in files if f["metadata"].get("package")})
    versions = sorted({str(f["metadata"].get("version_code")) for f in files if f["metadata"].get("version_code") is not None})
    stamps = sorted({f["metadata"].get("stamp_cert_sha256") for f in files if f["metadata"].get("stamp_cert_sha256")})
    splits = [f["metadata"].get("split") for f in files if f["metadata"].get("split")]
    findings: list[dict[str, str]] = []
    if group_input_duplicates:
        findings.append({"level": "ERROR", "code": "duplicate_input_filename",
                         "message": "The input batch contains duplicate APK basenames."})
    if len(packages) > 1:
        findings.append({"level": "ERROR", "code": "mixed_packages", "message": f"Multiple package IDs: {packages}"})
    if len(versions) > 1:
        findings.append({"level": "ERROR", "code": "mixed_versions", "message": f"Multiple version codes: {versions}"})
    if len(stamps) > 1:
        findings.append({"level": "ERROR", "code": "mixed_signing_stamps", "message": "Certificate stamp fingerprints differ"})
    if len(splits) != len(set(splits)):
        findings.append({"level": "ERROR", "code": "duplicate_split_identity", "message": "Duplicate manifest split identity found"})
    if not any(item["classification"] == "base" for item in files):
        findings.append({"level": "ERROR", "code": "base_apk_missing", "message": "No base.apk was supplied; configuration split set is incomplete"})
    if not findings:
        findings.append({"level": "INFO", "code": "batch_consistent", "message": "No cross-file identity mismatch detected"})

    passed = sum(f["status"] == "PASS" for f in files)
    warned = sum(f["status"] == "WARN" for f in files)
    errors = sum(f["status"] == "ERROR" for f in files)
    group_error = any(f["level"] == "ERROR" for f in findings)
    status = "INCOMPLETE" if group_error else ("INVALID" if errors else ("REVIEW" if warned else "PASS"))
    return {
        "schema_version": 1,
        "summary": {
            "file_count": len(files), "files_pass": passed, "files_warn": warned, "files_error": errors,
            "packages": packages, "version_codes": versions, "signing_stamp_count": len(stamps),
            "locale_splits": sorted(f["qualifier"] for f in files if f["classification"] == "locale"),
            "density_splits": sorted(f["qualifier"] for f in files if f["classification"] == "density"),
            "abi_splits": sorted(f["qualifier"] for f in files if f["classification"] == "abi"),
            "batch_status": status,
        },
        "group_findings": findings,
        "files": files,
    }


def render_markdown(report: dict[str, Any]) -> str:
    s = report["summary"]
    lines = [
        "# APK resource split audit", "",
        "Read-only inspection. The supplied signed APKs are not modified.", "",
        f"- Files: {s['file_count']} — {s['files_pass']} PASS, {s['files_warn']} WARN, {s['files_error']} ERROR",
        f"- Packages: {_safe_markdown_cell(', '.join(s['packages']) or 'unknown')}",
        f"- Versions: {_safe_markdown_cell(', '.join(s['version_codes']) or 'unknown')}",
        f"- Locale splits: {_safe_markdown_cell(', '.join(s['locale_splits']) or 'none')}",
        f"- Density splits: {_safe_markdown_cell(', '.join(s['density_splits']) or 'none')}",
        f"- ABI splits: {_safe_markdown_cell(', '.join(s['abi_splits']) or 'none')}",
        f"- Batch status: **{s['batch_status']}**", "",
        "| File | Split | Type | Size | ZIP entries | Images | Resource table | Status |",
        "|---|---|---|---:|---:|---:|---:|---|",
    ]
    for item in report["files"]:
        meta = item["metadata"]
        table = item["resource_table"]["size_bytes"] if item["resource_table"] else 0
        lines.append(
            f"| {_safe_markdown_cell(item['filename'])} | {_safe_markdown_cell(meta.get('split', 'unknown'))} | {_safe_markdown_cell(item['classification'])} | "
            f"{item['size_bytes']:,} | {item['zip']['entry_count']} | {len(item['images'])} | {table:,} | {item['status']} |"
        )
    lines += ["", "## Findings", ""]
    for item in report["group_findings"]:
        lines.append(f"- {_safe_markdown_cell(item['level'])} {_safe_markdown_cell(item['code'])}: {_safe_markdown_cell(item['message'])}")
    for item in report["files"]:
        for finding in item["findings"]:
            lines.append(f"- {_safe_markdown_cell(item['filename'])} — {_safe_markdown_cell(finding['level'])} {_safe_markdown_cell(finding['code'])}: {_safe_markdown_cell(finding['message'])}")
    lines += [
        "", "## Handling", "",
        "Locale translation completeness requires comparison with the matching base resource table and source string catalogue.",
        "Density resources and RTL/version-qualified fallbacks are retained. Identical image payloads are reported but not removed from signed APKs.",
        "The original package and signing metadata are never rewritten to impersonate Chat+. New Chat+ resources use an independent application ID.",
        "Signing-block structure is not cryptographic signature verification; use Android SDK Build Tools apksigner for that check.", "",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("apks", nargs="+", type=Path)
    parser.add_argument("--json", dest="json_path", type=Path)
    parser.add_argument("--markdown", dest="markdown_path", type=Path)
    args = parser.parse_args(argv)
    report = audit_batch(args.apks)
    payload = json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False) + "\n"
    if args.json_path:
        write_report(args.json_path, report)
    if args.markdown_path:
        write_report_text(args.markdown_path, render_markdown(report))
    if not args.json_path and not args.markdown_path:
        print(payload, end="")
    if report["summary"]["files_error"]:
        return 2
    if report["summary"]["batch_status"] == "INCOMPLETE":
        return 3
    if report["summary"]["batch_status"] == "REVIEW":
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
