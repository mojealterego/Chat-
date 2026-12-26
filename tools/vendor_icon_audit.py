#!/usr/bin/env python3
"""Read-only validator for the Chat+ ports of six xxxhdpi widget icons."""
from __future__ import annotations

import argparse
import json
import re
import stat
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

ANDROID = "{http://schemas.android.com/apk/res/android}"
EXPECTED_PACKAGE = "com.openai.chatgpt"
EXPECTED_SPLIT = "config.xxxhdpi"
EXPECTED_ICON_COUNT = 6


class IconAuditError(ValueError):
    """Raised when icon provenance metadata or a vector resource is invalid."""


def _safe_file(root: Path, relative: str, limit: int = 128 * 1024) -> bytes:
    path = Path(relative)
    if path.is_absolute() or not path.parts or any(p in ("", ".", "..") for p in path.parts):
        raise IconAuditError(f"unsafe resource path: {relative!r}")
    current = root
    for part in path.parts:
        current = current / part
        try:
            info = current.lstat()
        except OSError as exc:
            raise IconAuditError(f"missing resource: {relative}") from exc
        if stat.S_ISLNK(info.st_mode):
            raise IconAuditError(f"symlink resource rejected: {relative}")
    if not stat.S_ISREG(info.st_mode) or info.st_size > limit:
        raise IconAuditError(f"resource is not a bounded regular file: {relative}")
    data = current.read_bytes()
    if len(data) != info.st_size:
        raise IconAuditError(f"resource changed while read: {relative}")
    return data


def _validate_vector(data: bytes, metadata: dict[str, Any], name: str) -> None:
    try:
        element = ET.fromstring(data)
    except ET.ParseError as exc:
        raise IconAuditError(f"{name}: malformed vector XML") from exc
    if element.tag != "vector":
        raise IconAuditError(f"{name}: root element must be vector")
    width, height = metadata["logical_size_dp"]
    expected = {
        "width": f"{width:g}dp",
        "height": f"{height:g}dp",
        "viewportWidth": str(metadata["width_px"]),
        "viewportHeight": str(metadata["height_px"]),
    }
    for key, value in expected.items():
        if element.get(ANDROID + key) != value:
            raise IconAuditError(f"{name}: {key} does not match source dimensions")
    children = list(element)
    if len(children) != 1 or children[0].tag != "path":
        raise IconAuditError(f"{name}: expected exactly one compound path")
    path = children[0]
    if path.get(ANDROID + "fillType") != "evenOdd":
        raise IconAuditError(f"{name}: evenOdd fill is required to preserve counters")
    if path.get(ANDROID + "fillColor") != metadata["vector_fill_color"]:
        raise IconAuditError(f"{name}: fill color differs from source metadata")
    path_data = path.get(ANDROID + "pathData", "")
    tokens = re.findall(r"[MLZ]|[-+]?(?:\d+(?:\.\d*)?|\.\d+)", path_data)
    residue = re.sub(r"[MLZ]|[-+]?(?:\d+(?:\.\d*)?|\.\d+)|[\s,]", "", path_data)
    if residue or not tokens or tokens[0] != "M" or not path_data.endswith("Z"):
        raise IconAuditError(f"{name}: malformed or open path data")
    index = 0
    command: str | None = None
    while index < len(tokens):
        token = tokens[index]
        if token in ("M", "L"):
            if index + 2 >= len(tokens) or tokens[index + 1] in ("M", "L", "Z") or tokens[index + 2] in ("M", "L", "Z"):
                raise IconAuditError(f"{name}: path command lacks an x/y pair")
            command = token
            index += 3
        elif token == "Z":
            if command is None:
                raise IconAuditError(f"{name}: path closes without an open contour")
            command = None
            index += 1
        else:
            raise IconAuditError(f"{name}: coordinate without path command")
    if command is not None:
        raise IconAuditError(f"{name}: final contour is not closed")


def audit_icon_resources(repository_root: Path) -> dict[str, Any]:
    root = Path(repository_root).resolve()
    index_path = "apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json"
    try:
        manifest = json.loads(_safe_file(root, index_path, 64 * 1024).decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise IconAuditError("icon asset manifest is not valid UTF-8 JSON") from exc
    if manifest.get("source_package") != EXPECTED_PACKAGE or manifest.get("source_split") != EXPECTED_SPLIT:
        raise IconAuditError("source package or split identity mismatch")
    icons = manifest.get("icons")
    if not isinstance(icons, dict) or len(icons) != EXPECTED_ICON_COUNT:
        raise IconAuditError("exactly six supplied source icons must be catalogued")
    if manifest.get("catalog_widget_icon_count") != 13:
        raise IconAuditError("source resource table catalog count must remain 13")
    results = []
    for name, metadata in sorted(icons.items()):
        if not isinstance(name, str) or not name.startswith("widgets_icon_") or not isinstance(metadata, dict):
            raise IconAuditError("invalid icon identity or metadata")
        relative = metadata.get("vector_path")
        if not isinstance(relative, str) or not relative.startswith("android/app/src/main/res/drawable/"):
            raise IconAuditError(f"{name}: vector path is outside the Android drawable directory")
        _validate_vector(_safe_file(root, relative), metadata, name)
        results.append({
            "name": name,
            "vector_path": relative,
            "logical_size_dp": metadata["logical_size_dp"],
            "vector_status": "PASS",
        })
    return {
        "status": "PASS",
        "source_package": EXPECTED_PACKAGE,
        "source_split": EXPECTED_SPLIT,
        "catalog_widget_icon_count": 13,
        "supplied_and_validated": len(results),
        "not_supplied_in_this_batch": 13 - len(results),
        "icons": results,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        print(json.dumps(audit_icon_resources(args.root), ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}, ensure_ascii=False))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
