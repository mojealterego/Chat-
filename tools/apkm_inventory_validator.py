#!/usr/bin/env python3
"""Cross-validate APKM split, batch, source, package and stamp-sidecar inventories."""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

EXPECTED = {
    "apkm/all-splits-index.json": "splits",
    "apkm/source-metadata-2632129.json": "source",
    "apkm/package-audit-2632129.json": "package",
    "apkm/stamp-sidecars/index.json": "sidecars",
}
BATCHES = (
    "apkm/initial-batch-001.json",
    "apkm/initial-batch-002.json",
    "apkm/initial-batch-003.json",
)
NAME_RE = re.compile(r"^split_config\.([a-z0-9][a-z0-9._-]*)\.apk$")


class InventoryError(ValueError):
    pass


def _read_json(root: Path, relative: str) -> dict[str, Any]:
    path = root / relative
    if path.is_symlink() or not path.is_file():
        raise InventoryError(f"{relative}: missing, non-regular or symlinked file")
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise InventoryError(f"{relative}: cannot read valid UTF-8 JSON: {exc}") from exc
    if not isinstance(value, dict):
        raise InventoryError(f"{relative}: top-level JSON value must be an object")
    return value


def validate_inventory(root: Path) -> dict[str, Any]:
    root = root.resolve(strict=True)
    index = _read_json(root, "apkm/all-splits-index.json")
    source = _read_json(root, "apkm/source-metadata-2632129.json")
    package = _read_json(root, "apkm/package-audit-2632129.json")
    sidecars = _read_json(root, "apkm/stamp-sidecars/index.json")
    batches = [_read_json(root, path) for path in BATCHES]

    splits = index.get("splits")
    if not isinstance(splits, list) or not splits:
        raise InventoryError("split index must contain a non-empty splits array")
    if any(not isinstance(item, dict) for item in splits):
        raise InventoryError("every split entry must be an object")

    names: list[str] = []
    ids: list[str] = []
    total_bytes = 0
    class_counts = {"locale": 0, "density": 0, "abi": 0}
    split_by_name: dict[str, dict[str, Any]] = {}
    for item in splits:
        name, split_id = item.get("filename"), item.get("split")
        size, classification = item.get("size_bytes"), item.get("classification")
        if not isinstance(name, str) or not isinstance(split_id, str):
            raise InventoryError("split filename and split id must be strings")
        match = NAME_RE.fullmatch(name)
        if not match or split_id != f"config.{match.group(1)}":
            raise InventoryError(f"{name}: filename and split id disagree")
        if type(size) is not int or size < 0:
            raise InventoryError(f"{name}: size_bytes must be a non-negative integer")
        if classification not in class_counts:
            raise InventoryError(f"{name}: unknown split classification {classification!r}")
        names.append(name)
        ids.append(split_id)
        total_bytes += size
        class_counts[classification] += 1
        split_by_name[name] = item

    if len(names) != len(set(names)) or len(ids) != len(set(ids)):
        raise InventoryError("duplicate split filenames or IDs")
    if type(index.get("total_split_size_bytes")) is not int or index["total_split_size_bytes"] != total_bytes:
        raise InventoryError("split index total_split_size_bytes does not equal entry sum")

    batch_files: dict[str, str] = {}
    batch_counts: dict[str, int] = {}
    for expected_path, batch in zip(BATCHES, batches, strict=True):
        files = batch.get("files")
        if not isinstance(files, list):
            raise InventoryError(f"{expected_path}: files must be an array")
        batch_name = batch.get("batch")
        if not isinstance(batch_name, str) or not batch_name:
            raise InventoryError(f"{expected_path}: missing batch identifier")
        batch_counts[batch_name] = len(files)
        for item in files:
            if not isinstance(item, dict):
                raise InventoryError(f"{expected_path}: malformed file entry")
            filename = item.get("filename")
            if filename in batch_files:
                raise InventoryError(f"{filename}: appears in multiple batch manifests")
            batch_files[filename] = batch_name
            indexed = split_by_name.get(filename)
            if indexed is None:
                raise InventoryError(f"{filename}: batch entry missing from master split index")
            if item.get("split") != indexed.get("split") or item.get("size_bytes") != indexed.get("size_bytes"):
                raise InventoryError(f"{filename}: batch metadata differs from master index")
            if item.get("batch") not in (None, batch_name) or indexed.get("batch") not in (None, batch_name):
                raise InventoryError(f"{filename}: batch identifier mismatch")

    if set(batch_files) != set(names):
        missing = sorted(set(names) - set(batch_files))
        extra = sorted(set(batch_files) - set(names))
        raise InventoryError(f"batch coverage mismatch; missing={missing}, extra={extra}")

    expected_languages = source.get("expected_languages")
    expected_abis = source.get("expected_abis")
    expected_densities = index.get("coverage", {}).get("density_qualifiers")
    if not isinstance(expected_languages, list) or not isinstance(expected_abis, list) or not isinstance(expected_densities, list):
        raise InventoryError("source language/ABI or index density coverage is malformed")
    actual_languages = sorted(item["split"][7:] for item in splits if item["classification"] == "locale")
    abi_name_map = {"arm64_v8a": "arm64-v8a", "armeabi_v7a": "armeabi-v7a"}
    actual_abis = sorted(
        abi_name_map.get(item["split"][7:], item["split"][7:])
        for item in splits if item["classification"] == "abi"
    )
    actual_densities = sorted(item["split"][7:] for item in splits if item["classification"] == "density")
    if actual_languages != sorted(expected_languages):
        raise InventoryError("locale split set differs from source metadata")
    if actual_abis != sorted(expected_abis):
        raise InventoryError("ABI split set differs from source metadata")
    if actual_densities != sorted(expected_densities):
        raise InventoryError("density split set differs from index coverage")

    sidecar_names = sidecars.get("files")
    if not isinstance(sidecar_names, list) or len(sidecar_names) != len(set(sidecar_names)):
        raise InventoryError("sidecar index files must be a unique array")
    expected_sidecars = {name[:-4] + "-stamp-cert-sha256" for name in names}
    if set(sidecar_names) != expected_sidecars:
        raise InventoryError("stamp-sidecar index does not map one-to-one to all APK splits")
    if sidecars.get("sidecar_count") != len(expected_sidecars):
        raise InventoryError("stamp-sidecar count does not match its file list")
    dimensions = sidecars.get("split_dimensions", {})
    dimension_counts = {
        "language_splits": class_counts["locale"],
        "density_splits": class_counts["density"],
        "abi_splits": class_counts["abi"],
    }
    for key, expected_count in dimension_counts.items():
        values = dimensions.get(key)
        if not isinstance(values, list) or len(values) != expected_count:
            raise InventoryError(f"sidecar dimension {key} has incorrect coverage count")

    release = package.get("release", {})
    summary = package.get("summary", {})
    if index.get("package") != source.get("package") or index.get("package") != release.get("package"):
        raise InventoryError("package name differs across source, index and package audit")
    if index.get("version_code") != source.get("version_code") or index.get("version_code") != release.get("version_code"):
        raise InventoryError("version code differs across source, index and package audit")
    if index.get("min_sdk") != source.get("min_api") or index.get("min_sdk") != release.get("min_api"):
        raise InventoryError("minimum SDK differs across source, index and package audit")
    if summary.get("split_apks_received") != len(splits) or summary.get("split_apk_bytes") != total_bytes:
        raise InventoryError("package audit split count or byte total differs from master index")
    if index.get("base_apk_received") is False:
        missing = summary.get("missing_payloads")
        if not isinstance(missing, list) or "base.apk" not in missing:
            raise InventoryError("base APK is marked missing but package audit does not list it")
        if index.get("release_set_status") != "INCOMPLETE" or summary.get("release_status") != "INCOMPLETE":
            raise InventoryError("release cannot be complete while base.apk is missing")

    return {
        "status": "PASS",
        "split_count": len(splits),
        "split_bytes": total_bytes,
        "class_counts": class_counts,
        "batch_counts": batch_counts,
        "sidecar_count": len(sidecar_names),
        "base_apk_received": index.get("base_apk_received"),
        "release_status": summary.get("release_status"),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    try:
        report = validate_inventory(args.root)
    except (InventoryError, OSError, RuntimeError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
