#!/usr/bin/env python3
"""Bounded, read-only audit of Compose Multiplatform CVR catalogs in files, trees, or ZIP archives."""
from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
import os
import re
import stat
import zipfile
from collections import Counter, defaultdict
from pathlib import Path, PurePosixPath
from typing import Any

MAX_FILE_BYTES = 4 * 1024 * 1024
MAX_TOTAL_BYTES = 64 * 1024 * 1024
MAX_ARCHIVE_BYTES = 128 * 1024 * 1024
MAX_ARCHIVE_ENTRIES = 20_000
MAX_CATALOGS = 5_000
MAX_LINES = 50_000
MAX_KEY_BYTES = 512
MAX_VALUE_BYTES = 64 * 1024
MAX_COMPRESSION_RATIO = 500
KEY_RE = re.compile(r"^[A-Za-z0-9_.$-]+$")
PLACEHOLDER_RE = re.compile(r"%(?:[1-9][0-9]*\$)?[a-zA-Z]")


class CatalogError(ValueError):
    """Raised when an input is malformed or exceeds a safety bound."""


def parse_catalog(data: bytes) -> dict[str, Any]:
    if len(data) > MAX_FILE_BYTES:
        raise CatalogError("catalog exceeds maximum file size")
    try:
        text = data.decode("utf-8", errors="strict")
    except UnicodeDecodeError as exc:
        raise CatalogError("catalog is not valid UTF-8") from exc
    if text.startswith("\ufeff"):
        raise CatalogError("UTF-8 BOM is not accepted")
    lines = text.splitlines()
    if not lines or lines[0] != "version:0":
        raise CatalogError("unsupported or missing catalog version")
    if len(lines) - 1 > MAX_LINES:
        raise CatalogError("catalog exceeds maximum line count")

    entries: list[dict[str, Any]] = []
    key_counts: Counter[str] = Counter()
    for line_number, line in enumerate(lines[1:], start=2):
        if not line:
            continue
        parts = line.split("|")
        if len(parts) != 3 or parts[0] != "string":
            raise CatalogError(f"line {line_number}: expected string|key|base64")
        _, key, encoded = parts
        key_bytes = key.encode("utf-8", errors="strict")
        if not key or len(key_bytes) > MAX_KEY_BYTES or not KEY_RE.fullmatch(key):
            raise CatalogError(f"line {line_number}: invalid resource key")
        try:
            raw_value = base64.b64decode(encoded, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise CatalogError(f"line {line_number}: invalid Base64 value") from exc
        if len(raw_value) > MAX_VALUE_BYTES:
            raise CatalogError(f"line {line_number}: decoded value exceeds limit")
        try:
            value = raw_value.decode("utf-8", errors="strict")
        except UnicodeDecodeError as exc:
            raise CatalogError(f"line {line_number}: value is not valid UTF-8") from exc
        if "\x00" in value:
            raise CatalogError(f"line {line_number}: NUL in resource value")
        key_counts[key] += 1
        entries.append({
            "ordinal": len(entries),
            "key": key,
            "value": value,
            "value_sha256": hashlib.sha256(raw_value).hexdigest(),
            "placeholders": PLACEHOLDER_RE.findall(value),
            "line": line_number,
        })

    if not entries:
        raise CatalogError("catalog contains no string resources")
    duplicates = {key: count for key, count in sorted(key_counts.items()) if count > 1}
    return {
        "format": "compose-multiplatform-cvr",
        "version": 0,
        "entry_count": len(entries),
        "duplicate_key_count": sum(count - 1 for count in duplicates.values()),
        "duplicate_keys": duplicates,
        "sha256": hashlib.sha256(data).hexdigest(),
        "entries": entries,
    }


def _read_regular_file(path: Path) -> bytes:
    flags = os.O_RDONLY | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    descriptor = os.open(path, flags)
    try:
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode):
            raise CatalogError(f"not a regular file: {path}")
        if metadata.st_size > MAX_FILE_BYTES:
            raise CatalogError(f"catalog exceeds maximum file size: {path}")
        chunks = bytearray()
        with os.fdopen(descriptor, "rb", closefd=False) as stream:
            while len(chunks) <= MAX_FILE_BYTES:
                chunk = stream.read(min(64 * 1024, MAX_FILE_BYTES + 1 - len(chunks)))
                if not chunk:
                    break
                chunks.extend(chunk)
        if len(chunks) > MAX_FILE_BYTES:
            raise CatalogError(f"catalog exceeds maximum file size: {path}")
        return bytes(chunks)
    finally:
        os.close(descriptor)


def _locale_for_parts(parts: tuple[str, ...]) -> str | None:
    for index in range(len(parts) - 2, -1, -1):
        name = parts[index]
        if name == "values":
            return "default"
        if name.startswith("values-") and len(name) > len("values-"):
            return name[len("values-"):]
    return None


def _module_for_parts(parts: tuple[str, ...]) -> str:
    for index in range(len(parts) - 2, -1, -1):
        name = parts[index]
        if name == "values" or name.startswith("values-"):
            return "/".join(parts[:index])
    return "/".join(parts[:-1])


def _catalog_record(path: str, data: bytes, parts: tuple[str, ...]) -> dict[str, Any]:
    parsed = parse_catalog(data)
    return {
        "path": path,
        "module": _module_for_parts(parts),
        "locale": _locale_for_parts(parts),
        "source_bytes": len(data),
        "entry_count": parsed["entry_count"],
        "duplicate_key_count": parsed["duplicate_key_count"],
        "duplicate_keys": parsed["duplicate_keys"],
        "sha256": parsed["sha256"],
        "_entries": parsed["entries"],
    }


def _read_zip_catalogs(archive_path: Path) -> list[dict[str, Any]]:
    if archive_path.stat().st_size > MAX_ARCHIVE_BYTES:
        raise CatalogError("ZIP archive exceeds maximum compressed size")
    records = []
    seen_names: set[str] = set()
    total_bytes = 0
    try:
        with zipfile.ZipFile(archive_path) as archive:
            infos = archive.infolist()
            if len(infos) > MAX_ARCHIVE_ENTRIES:
                raise CatalogError("ZIP archive exceeds maximum entry count")
            for info in infos:
                name = info.filename
                if "\\" in name:
                    raise CatalogError(f"ZIP entry uses an invalid path separator: {name}")
                pure = PurePosixPath(name)
                if pure.is_absolute() or ".." in pure.parts:
                    raise CatalogError(f"unsafe ZIP entry path: {name}")
                mode = info.external_attr >> 16
                if stat.S_ISLNK(mode):
                    raise CatalogError(f"symbolic link in ZIP archive: {name}")
                if not name.lower().endswith(".cvr") or info.is_dir():
                    continue
                if name in seen_names:
                    raise CatalogError(f"duplicate ZIP catalog path: {name}")
                seen_names.add(name)
                if info.flag_bits & 0x1:
                    raise CatalogError(f"encrypted ZIP catalog is not supported: {name}")
                if info.file_size > MAX_FILE_BYTES:
                    raise CatalogError(f"catalog exceeds maximum file size: {name}")
                if info.file_size and (info.compress_size == 0 or info.file_size / info.compress_size > MAX_COMPRESSION_RATIO):
                    raise CatalogError(f"catalog compression ratio exceeds safety limit: {name}")
                total_bytes += info.file_size
                if total_bytes > MAX_TOTAL_BYTES:
                    raise CatalogError("combined catalog input exceeds maximum total size")
                try:
                    data = archive.read(info)
                except (OSError, RuntimeError, zipfile.BadZipFile) as exc:
                    raise CatalogError(f"cannot read ZIP catalog {name}: {exc}") from exc
                if len(data) != info.file_size:
                    raise CatalogError(f"ZIP catalog size mismatch: {name}")
                records.append(_catalog_record(name, data, pure.parts))
    except zipfile.BadZipFile as exc:
        raise CatalogError(f"invalid ZIP archive: {archive_path}") from exc
    if not records:
        raise CatalogError("no .cvr catalogs found in ZIP archive")
    if len(records) > MAX_CATALOGS:
        raise CatalogError(f"catalog count exceeds maximum of {MAX_CATALOGS}")
    return sorted(records, key=lambda item: item["path"])


def _expand_file_or_directory(paths: list[Path]) -> list[Path]:
    if not paths:
        raise CatalogError("at least one catalog path is required")
    discovered: dict[str, Path] = {}
    for supplied in paths:
        if supplied.is_symlink():
            raise CatalogError(f"symbolic links are not accepted: {supplied}")
        if supplied.is_file():
            candidates = [supplied]
        elif supplied.is_dir():
            candidates = []
            for root, directories, filenames in os.walk(supplied, followlinks=False):
                root_path = Path(root)
                directories[:] = sorted(name for name in directories if not (root_path / name).is_symlink())
                for filename in sorted(filenames):
                    candidate = root_path / filename
                    if candidate.suffix.lower() == ".cvr":
                        if candidate.is_symlink():
                            raise CatalogError(f"symbolic link catalog is not accepted: {candidate}")
                        candidates.append(candidate)
        else:
            raise CatalogError(f"input does not exist or is not a regular file/directory: {supplied}")
        for candidate in candidates:
            if candidate.suffix.lower() != ".cvr":
                raise CatalogError(f"expected a .cvr catalog file or ZIP archive: {candidate}")
            discovered[str(candidate.absolute())] = candidate
            if len(discovered) > MAX_CATALOGS:
                raise CatalogError(f"catalog count exceeds maximum of {MAX_CATALOGS}")
    expanded = [discovered[key] for key in sorted(discovered)]
    if not expanded:
        raise CatalogError("no .cvr catalogs found in supplied paths")
    return expanded


def _analyze_locales(records: list[dict[str, Any]]) -> dict[str, Any]:
    modules: dict[str, dict[str, dict[str, Any]]] = defaultdict(dict)
    for record in records:
        module = record["module"]
        locale = record["locale"] or "unknown"
        if locale in modules[module]:
            raise CatalogError(f"multiple catalogs for module/locale pair: {module} / {locale}")
        modules[module][locale] = record

    module_reports = []
    warnings = []
    for module, locales in sorted(modules.items()):
        base = locales.get("default")
        module_warning_count = 0
        locale_reports = []
        if base:
            base_entries = base["_entries"]
            for locale, record in sorted(locales.items()):
                if locale == "default":
                    continue
                entries = record["_entries"]
                if len(entries) != len(base_entries):
                    warnings.append({
                        "module": module,
                        "locale": locale,
                        "kind": "entry_count_mismatch",
                        "expected": len(base_entries),
                        "actual": len(entries),
                    })
                    module_warning_count += 1
                    continue
                key_mismatch = [
                    index for index, (left, right) in enumerate(zip(base_entries, entries))
                    if left["key"] != right["key"]
                ]
                if key_mismatch:
                    warnings.append({
                        "module": module,
                        "locale": locale,
                        "kind": "key_sequence_mismatch",
                        "ordinals": key_mismatch[:100],
                        "mismatch_count": len(key_mismatch),
                    })
                    module_warning_count += 1
                placeholder_mismatch = [
                    index for index, (left, right) in enumerate(zip(base_entries, entries))
                    if Counter(left["placeholders"]) != Counter(right["placeholders"])
                ]
                if placeholder_mismatch:
                    warnings.append({
                        "module": module,
                        "locale": locale,
                        "kind": "placeholder_multiset_mismatch",
                        "ordinals": placeholder_mismatch[:100],
                        "mismatch_count": len(placeholder_mismatch),
                    })
                    module_warning_count += 1
                locale_reports.append({
                    "locale": locale,
                    "entry_count": len(entries),
                    "untranslated_entry_count": sum(
                        left["value_sha256"] == right["value_sha256"]
                        for left, right in zip(base_entries, entries)
                    ),
                })
        module_reports.append({
            "module": module,
            "locale_count": len(locales),
            "has_default_catalog": base is not None,
            "default_entry_count": base["entry_count"] if base else None,
            "locales": sorted(locales),
            "warnings": module_warning_count,
            "locale_comparisons": locale_reports,
        })
    return {
        "module_count": len(modules),
        "modules": module_reports,
        "warning_count": len(warnings),
        "warnings": warnings,
    }


def audit_paths(paths: list[Path]) -> dict[str, Any]:
    if len(paths) == 1 and paths[0].suffix.lower() == ".zip":
        records = _read_zip_catalogs(paths[0])
        total_source_bytes = sum(record["source_bytes"] for record in records)
    else:
        expanded = _expand_file_or_directory(paths)
        records = []
        total_source_bytes = 0
        for path in expanded:
            data = _read_regular_file(path)
            total_source_bytes += len(data)
            if total_source_bytes > MAX_TOTAL_BYTES:
                raise CatalogError("combined catalog input exceeds maximum total size")
            records.append(_catalog_record(str(path), data, tuple(path.parts)))

    locale_report = _analyze_locales(records)
    duplicate_key_count = sum(record["duplicate_key_count"] for record in records)
    public_records = [
        {key: value for key, value in record.items() if key != "_entries"}
        for record in records
    ]
    return {
        "schema_version": 2,
        "catalog_count": len(records),
        "source_bytes": total_source_bytes,
        "entry_count": sum(record["entry_count"] for record in records),
        "duplicate_key_occurrences": duplicate_key_count,
        "catalogs": public_records,
        **locale_report,
        "status": "WARN" if locale_report["warning_count"] else "PASS",
    }


def _write_report(path: Path, rendered: str, inputs: list[Path]) -> None:
    resolved_inputs = {item.resolve(strict=True) for item in inputs if item.is_file()}
    if path.resolve(strict=False) in resolved_inputs:
        raise CatalogError("JSON report path must not overwrite an input file")
    if path.is_symlink():
        raise CatalogError("JSON report path must not be a symlink")
    path.write_text(rendered, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", nargs="+", type=Path, help="CVR files, directories, or one ZIP archive")
    parser.add_argument("--json", dest="json_path", type=Path)
    args = parser.parse_args()
    try:
        report = audit_paths(args.catalog)
        rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.json_path:
            _write_report(args.json_path, rendered, args.catalog)
    except (CatalogError, OSError, zipfile.BadZipFile) as exc:
        parser.exit(2, f"ERROR: {exc}\n")
    print(rendered, end="")
    return 1 if report["status"] == "WARN" else 0


if __name__ == "__main__":
    raise SystemExit(main())
