#!/usr/bin/env python3
"""Strict, bounded, read-only parser and auditor for Compose Multiplatform .cvr catalogs."""
from __future__ import annotations

import argparse
import base64
import binascii
import hashlib
import json
import os
import re
import stat
from pathlib import Path
from typing import Any

MAX_FILE_BYTES = 4 * 1024 * 1024
MAX_TOTAL_BYTES = 64 * 1024 * 1024
MAX_CATALOGS = 5_000
MAX_LINES = 50_000
MAX_KEY_BYTES = 512
MAX_VALUE_BYTES = 64 * 1024
KEY_RE = re.compile(r"^[A-Za-z0-9_.$-]+$")
PLACEHOLDER_RE = re.compile(r"%(?:[1-9][0-9]*\$)?[a-zA-Z]")


class CatalogError(ValueError):
    """Raised when a catalog is malformed or exceeds a safety bound."""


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
    seen: set[str] = set()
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
        if key in seen:
            raise CatalogError(f"line {line_number}: duplicate resource key")
        seen.add(key)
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
        entries.append({
            "key": key,
            "value": value,
            "value_sha256": hashlib.sha256(raw_value).hexdigest(),
            "placeholders": PLACEHOLDER_RE.findall(value),
            "line": line_number,
        })

    if not entries:
        raise CatalogError("catalog contains no string resources")
    return {
        "format": "compose-multiplatform-cvr",
        "version": 0,
        "entry_count": len(entries),
        "sha256": hashlib.sha256(data).hexdigest(),
        "entries": entries,
    }


def _read_catalog_file(path: Path) -> bytes:
    """Open one regular file without following a final-component symlink; enforce bounds while reading."""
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


def _expand_catalog_inputs(paths: list[Path]) -> list[Path]:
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
                directories[:] = sorted(
                    name for name in directories
                    if not (root_path / name).is_symlink()
                )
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
                raise CatalogError(f"expected a .cvr catalog file: {candidate}")
            identity = str(candidate.absolute())
            discovered[identity] = candidate
            if len(discovered) > MAX_CATALOGS:
                raise CatalogError(f"catalog count exceeds maximum of {MAX_CATALOGS}")

    expanded = [discovered[key] for key in sorted(discovered)]
    if not expanded:
        raise CatalogError("no .cvr catalogs found in supplied paths")
    return expanded


def _locale_for_path(path: Path) -> str | None:
    """Return Android values qualifier for a catalog, or None when no values ancestor exists."""
    for parent in path.parents:
        name = parent.name
        if name == "values":
            return "default"
        if name.startswith("values-") and len(name) > len("values-"):
            return name[len("values-"):]
    return None


def audit_paths(paths: list[Path]) -> dict[str, Any]:
    expanded = _expand_catalog_inputs(paths)
    results = []
    merged: dict[tuple[str | None, str], list[dict[str, Any]]] = {}
    total_bytes = 0
    for path in expanded:
        payload = _read_catalog_file(path)
        total_bytes += len(payload)
        if total_bytes > MAX_TOTAL_BYTES:
            raise CatalogError("combined catalog input exceeds maximum total size")
        parsed = parse_catalog(payload)
        locale = _locale_for_path(path)
        results.append({"path": path.as_posix(), "locale": locale, **parsed})
        for entry in parsed["entries"]:
            merged.setdefault((locale, entry["key"]), []).append({
                "path": path.as_posix(),
                "locale": locale,
                "value": entry["value"],
                "value_sha256": entry["value_sha256"],
            })
    conflicts = [
        {"locale": locale, "key": key, "definitions": definitions}
        for (locale, key), definitions in sorted(merged.items(), key=lambda item: (item[0][0] or "", item[0][1]))
        if len({item["value_sha256"] for item in definitions}) > 1
    ]
    return {
        "schema_version": 1,
        "catalog_count": len(results),
        "total_bytes": total_bytes,
        "catalogs": results,
        "unique_key_count": len(merged),
        "conflict_count": len(conflicts),
        "conflicts": conflicts,
        "status": "ERROR" if conflicts else "PASS",
    }


def _write_report(path: Path, rendered: str, inputs: list[Path]) -> None:
    resolved_inputs = {item.resolve(strict=True) for item in inputs if item.is_file()}
    resolved_output = path.resolve(strict=False)
    if resolved_output in resolved_inputs:
        raise CatalogError("JSON report path must not overwrite an input catalog")
    if path.is_symlink():
        raise CatalogError("JSON report path must not be a symlink")
    path.write_text(rendered, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog", nargs="+", type=Path, help="one or more .cvr files or directories to scan recursively")
    parser.add_argument("--json", dest="json_path", type=Path)
    args = parser.parse_args()
    try:
        report = audit_paths(args.catalog)
        rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
        if args.json_path:
            _write_report(args.json_path, rendered, args.catalog)
    except (CatalogError, OSError) as exc:
        parser.exit(2, f"ERROR: {exc}\n")
    print(rendered, end="")
    return 1 if report["status"] == "ERROR" else 0


if __name__ == "__main__":
    raise SystemExit(main())
