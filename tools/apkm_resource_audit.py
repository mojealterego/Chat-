#!/usr/bin/env python3
"""Read-only, defensive inspection of Android locale/density APK splits."""
from __future__ import annotations

import argparse
import hashlib
import json
import struct
import zipfile
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from typing import Any

try:
    from .apkm_audit import AuditError, parse_binary_manifest, _signing_block
except ImportError:
    from apkm_audit import AuditError, parse_binary_manifest, _signing_block

DENSITIES = {"ldpi", "mdpi", "tvdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"}
ABIS = {"armeabi-v7a", "arm64-v8a", "x86", "x86_64", "riscv64"}
RASTER_EXTENSIONS = {".png", ".webp", ".jpg", ".jpeg", ".avif"}
MAX_APK_BYTES = 100 * 1024 * 1024
MAX_ENTRY_BYTES = 100 * 1024 * 1024
MAX_TOTAL_BYTES = 500 * 1024 * 1024
MAX_IMAGE_BYTES = 40 * 1024 * 1024
MAX_IMAGE_PIXELS = 40_000_000
MAX_COMPRESSION_RATIO = 250.0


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
    if not grouped.get("manifest"):
        raise AuditError("manifest root element missing")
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
    if not path.is_file():
        raise AuditError(f"not a regular file: {path}")
    size = path.stat().st_size
    result: dict[str, Any] = {
        "filename": path.name, "size_bytes": size, "sha256": None, "status": "PASS",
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

    if size <= 0 or size > MAX_APK_BYTES:
        finding("ERROR", "apk_size_invalid", f"APK size {size} is outside allowed bounds")
        return result

    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    result["sha256"] = digest.hexdigest()

    try:
        raw = path.read_bytes()
        with zipfile.ZipFile(path, "r") as archive:
            infos = archive.infolist()
            names = [entry.filename for entry in infos]
            result["zip"]["entry_count"] = len(infos)
            duplicates = sorted(name for name, count in Counter(names).items() if count > 1)
            if duplicates:
                finding("ERROR", "duplicate_zip_paths", f"Duplicate ZIP paths: {duplicates[:8]}")

            extensions: Counter[str] = Counter()
            directories: Counter[str] = Counter()
            payload_hashes: dict[str, list[str]] = defaultdict(list)
            total = 0

            for info in infos:
                member = PurePosixPath(info.filename)
                if member.is_absolute() or ".." in member.parts or "\\" in info.filename:
                    finding("ERROR", "unsafe_zip_path", f"Unsafe ZIP path: {info.filename}")
                if info.flag_bits & 0x1:
                    finding("ERROR", "encrypted_entry", f"Encrypted ZIP entry: {info.filename}")
                if info.file_size > MAX_ENTRY_BYTES:
                    finding("ERROR", "entry_size_limit", f"Entry exceeds size limit: {info.filename}")
                if info.compress_size == 0 and info.file_size > 0:
                    finding("ERROR", "invalid_compressed_size", f"Invalid compressed size: {info.filename}")
                elif info.compress_size and info.file_size / info.compress_size > MAX_COMPRESSION_RATIO:
                    finding("WARN", "high_compression_ratio", f"Unusual compression ratio: {info.filename}")
                total += info.file_size
                suffix = member.suffix.lower() or "[none]"
                extensions[suffix] += 1
                if info.filename.startswith("res/"):
                    parts = info.filename.split("/")
                    if len(parts) >= 2:
                        directories["/".join(parts[:2])] += 1
                if suffix in RASTER_EXTENSIONS and info.file_size <= MAX_IMAGE_BYTES:
                    image = image_metadata(info.filename, archive.read(info.filename))
                    result["images"].append(image)
                    payload_hashes[image["sha256"]].append(info.filename)
                    if image["validation"] != "decoded":
                        finding("WARN", "image_validation_unavailable", "Pillow unavailable; raster bytes inventoried but not decoded")
                elif suffix in RASTER_EXTENSIONS:
                    finding("ERROR", "image_size_limit", f"Raster entry exceeds size limit: {info.filename}")

            result["zip"]["uncompressed_bytes"] = total
            result["file_extensions"] = dict(sorted(extensions.items()))
            result["resource_directories"] = dict(sorted(directories.items()))
            if total > MAX_TOTAL_BYTES:
                finding("ERROR", "archive_expansion_limit", "Uncompressed archive exceeds safety limit")
            bad_entry = archive.testzip()
            if bad_entry:
                result["zip"]["crc"] = "failed"
                finding("ERROR", "zip_crc_failure", f"CRC failure in {bad_entry}")
            else:
                result["zip"]["crc"] = "ok"

            if "AndroidManifest.xml" not in names:
                finding("ERROR", "manifest_missing", "AndroidManifest.xml missing")
            else:
                meta = manifest_metadata(archive.read("AndroidManifest.xml"))
                result["metadata"] = meta
                if path.name == "base.apk" and not meta.get("split"):
                    result["classification"], result["qualifier"] = "base", None
                else:
                    result["classification"], result["qualifier"] = classify_split(meta.get("split"))
                if not meta.get("package") or meta.get("version_code") is None:
                    finding("ERROR", "manifest_identity_missing", "Package or versionCode missing")
                if path.name.startswith("split_config."):
                    expected = f"config.{path.stem.removeprefix('split_config.')}"
                    if meta.get("split") != expected:
                        finding("WARN", "split_filename_mismatch", f"Filename implies {expected}; manifest contains {meta.get('split')}")

            table = next((entry for entry in infos if entry.filename == "resources.arsc"), None)
            if table:
                result["resource_table"] = {
                    "size_bytes": table.file_size,
                    "compressed_bytes": table.compress_size,
                    "zip_method": "stored" if table.compress_type == zipfile.ZIP_STORED else "compressed",
                }
            elif result["classification"] not in {"abi", "base"}:
                finding("WARN", "resource_table_missing", "resources.arsc absent from a resource configuration split")

            stamp = archive.read("stamp-cert-sha256") if "stamp-cert-sha256" in names else b""
            if len(stamp) == 32:
                result["metadata"]["stamp_cert_sha256"] = stamp.hex()
            else:
                finding("WARN", "stamp_fingerprint_unavailable", "stamp-cert-sha256 missing or not 32 bytes")

            present, block_size = _signing_block(raw, archive.start_dir)
            result["metadata"]["signing_block_present"] = present
            result["metadata"]["signing_block_bytes"] = block_size
            if not present:
                finding("WARN", "signing_block_not_detected", "APK signing block not detected")

            result["duplicate_payload_groups"] = [
                paths for paths in payload_hashes.values() if len(paths) > 1
            ]
            if result["duplicate_payload_groups"]:
                finding("INFO", "duplicate_image_payloads",
                        f"{len(result['duplicate_payload_groups'])} identical raster payload group(s); not removed")
    except (OSError, zipfile.BadZipFile, RuntimeError, ValueError, UnicodeError,
            IndexError, KeyError, struct.error, AuditError) as exc:
        finding("ERROR", "apk_read_error", str(exc))
    return result


def audit_batch(paths: list[Path]) -> dict[str, Any]:
    files = [audit_resource_apk(path) for path in paths]
    packages = sorted({f["metadata"].get("package") for f in files if f["metadata"].get("package")})
    versions = sorted({str(f["metadata"].get("version_code")) for f in files if f["metadata"].get("version_code") is not None})
    stamps = sorted({f["metadata"].get("stamp_cert_sha256") for f in files if f["metadata"].get("stamp_cert_sha256")})
    splits = [f["metadata"].get("split") for f in files if f["metadata"].get("split")]
    findings: list[dict[str, str]] = []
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
        f"- Packages: {', '.join(s['packages']) or 'unknown'}",
        f"- Versions: {', '.join(s['version_codes']) or 'unknown'}",
        f"- Locale splits: {', '.join(s['locale_splits']) or 'none'}",
        f"- Density splits: {', '.join(s['density_splits']) or 'none'}",
        f"- ABI splits: {', '.join(s['abi_splits']) or 'none'}",
        f"- Batch status: **{s['batch_status']}**", "",
        "| File | Split | Type | Size | ZIP entries | Images | Resource table | Status |",
        "|---|---|---|---:|---:|---:|---:|---|",
    ]
    for item in report["files"]:
        meta = item["metadata"]
        table = item["resource_table"]["size_bytes"] if item["resource_table"] else 0
        lines.append(
            f"| {item['filename']} | {meta.get('split', 'unknown')} | {item['classification']} | "
            f"{item['size_bytes']:,} | {item['zip']['entry_count']} | {len(item['images'])} | {table:,} | {item['status']} |"
        )
    lines += ["", "## Findings", ""]
    for item in report["group_findings"]:
        lines.append(f"- {item['level']} {item['code']}: {item['message']}")
    for item in report["files"]:
        for finding in item["findings"]:
            lines.append(f"- {item['filename']} — {finding['level']} {finding['code']}: {finding['message']}")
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
    payload = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.json_path:
        args.json_path.parent.mkdir(parents=True, exist_ok=True)
        args.json_path.write_text(payload, encoding="utf-8")
    if args.markdown_path:
        args.markdown_path.parent.mkdir(parents=True, exist_ok=True)
        args.markdown_path.write_text(render_markdown(report), encoding="utf-8")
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
