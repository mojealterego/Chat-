#!/usr/bin/env python3
"""Read-only validation of Chat+ vector redesigns and their source provenance."""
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
EXPECTED_WIDGET_COUNT = 13
EXPECTED_EXTERNAL_COUNT = 3
EXPECTED_GROUPS = {"icons": 13, "external_icons": 3, "reaction_icons": 5, "onboarding_icons": 1, "subagent_icons": 50, "utility_icons": 4, "health_icons": 2, "health_illustrations": 4, "framework_ui_icons": 42}
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_COLOR = re.compile(r"^#(?:[0-9A-Fa-f]{6}|[0-9A-Fa-f]{8})$")
_TOKEN = re.compile(r"[MLCQZ]|[-+]?(?:\d+(?:\.\d*)?|\.\d+)")
_ARITY = {"M": 2, "L": 2, "H": 1, "V": 1, "C": 6, "Q": 4, "Z": 0}


class IconAuditError(ValueError):
    """Raised when source metadata or a generated vector resource is invalid."""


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


def _validate_path_data(path_data: str, name: str, filled: bool) -> None:
    tokens = _TOKEN.findall(path_data)
    residue = _TOKEN.sub("", path_data)
    if residue.strip(" ,\\t\\r\\n") or not tokens or tokens[0] != "M":
        raise IconAuditError(f"{name}: malformed path data")
    index = 0
    commands: list[str] = []
    while index < len(tokens):
        command = tokens[index]
        if command not in _ARITY:
            raise IconAuditError(f"{name}: unexpected coordinate or unsupported path command")
        commands.append(command)
        index += 1
        count = _ARITY[command]
        if index + count > len(tokens):
            raise IconAuditError(f"{name}: path command lacks coordinates")
        if any(value in _ARITY for value in tokens[index:index + count]):
            raise IconAuditError(f"{name}: path command has incomplete coordinates")
        index += count
    if filled and commands[-1] != "Z":
        raise IconAuditError(f"{name}: filled path is not closed")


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
    if "auto_mirrored" in metadata:
        expected_mirroring = "true" if metadata["auto_mirrored"] else "false"
        if element.get(ANDROID + "autoMirrored") != expected_mirroring:
            raise IconAuditError(f"{name}: autoMirrored does not match source metadata")
    paths = list(element)
    if not paths or any(path.tag != "path" for path in paths):
        raise IconAuditError(f"{name}: expected one or more direct path elements")
    for path in paths:
        fill = path.get(ANDROID + "fillColor")
        stroke = path.get(ANDROID + "strokeColor")
        if not fill and not stroke:
            raise IconAuditError(f"{name}: path must declare a fill or stroke color")
        if fill and not _COLOR.fullmatch(fill):
            raise IconAuditError(f"{name}: invalid fill color")
        if stroke:
            if not _COLOR.fullmatch(stroke):
                raise IconAuditError(f"{name}: invalid stroke color")
            try:
                if float(path.get(ANDROID + "strokeWidth", "0")) <= 0:
                    raise ValueError
            except ValueError as exc:
                raise IconAuditError(f"{name}: stroke width must be positive") from exc
        path_data = path.get(ANDROID + "pathData", "")
        filled = bool(fill and not (len(fill) == 9 and fill[-2:].lower() == "00"))
        _validate_path_data(path_data, name, filled)


def _validate_source_metadata(metadata: dict[str, Any], name: str) -> None:
    if not isinstance(metadata, dict):
        raise IconAuditError(f"{name}: metadata must be an object")
    if not isinstance(metadata.get("source_bytes"), int) or metadata["source_bytes"] <= 0:
        raise IconAuditError(f"{name}: invalid source byte size")
    if not isinstance(metadata.get("source_sha256"), str) or not _SHA256.fullmatch(metadata["source_sha256"]):
        raise IconAuditError(f"{name}: invalid source SHA-256")
    if not isinstance(metadata.get("width_px"), int) or not isinstance(metadata.get("height_px"), int):
        raise IconAuditError(f"{name}: invalid source dimensions")
    if metadata["width_px"] <= 0 or metadata["height_px"] <= 0:
        raise IconAuditError(f"{name}: source dimensions must be positive")
    size = metadata.get("logical_size_dp")
    if not isinstance(size, list) or len(size) != 2 or any(not isinstance(v, (int, float)) or v <= 0 for v in size):
        raise IconAuditError(f"{name}: invalid logical dp size")


def audit_icon_resources(repository_root: Path) -> dict[str, Any]:
    root = Path(repository_root).resolve()
    index_path = "apkm/source-assets/split_config.xxxhdpi/icon-assets-manifest.json"
    try:
        manifest = json.loads(_safe_file(root, index_path, 64 * 1024).decode("utf-8"))
    except (UnicodeError, json.JSONDecodeError) as exc:
        raise IconAuditError("icon asset manifest is not valid UTF-8 JSON") from exc
    if manifest.get("source_package") != EXPECTED_PACKAGE or manifest.get("source_split") != EXPECTED_SPLIT:
        raise IconAuditError("source package or split identity mismatch")
    if manifest.get("catalog_widget_icon_count") != EXPECTED_WIDGET_COUNT:
        raise IconAuditError("resource-table widget icon count must remain 13")
    groups = tuple(EXPECTED_GROUPS.items())
    results = []
    for group_name, expected_count in groups:
        items = manifest.get(group_name)
        if not isinstance(items, dict) or len(items) != expected_count:
            raise IconAuditError(f"{group_name}: expected exactly {expected_count} entries")
        for name, metadata in sorted(items.items()):
            _validate_source_metadata(metadata, name)
            prefixes = {
                "icons": "widgets_icon_",
                "external_icons": ("olympic_connections_", "dots_reaction_"),
                "reaction_icons": "dots_reaction_",
                "onboarding_icons": "dots_onboarding_",
                "subagent_icons": "codex_ui_subagent_",
                "utility_icons": "codex_ui_",
                "health_icons": "chatgpt_health_",
                "health_illustrations": "chatgpt_health_",
                "framework_ui_icons": "chatplus_framework_",
            }
            allowed = prefixes[group_name]
            if not name.startswith(allowed):
                raise IconAuditError(f"{name}: invalid identity for {group_name}")
            relative = metadata.get("vector_path")
            if not isinstance(relative, str) or not re.fullmatch(r"android/app/src/main/res/drawable(?:-[A-Za-z0-9_-]+)?/[A-Za-z0-9_]+\.xml", relative):
                raise IconAuditError(f"{name}: vector path is outside the Android drawable directory")
            _validate_vector(_safe_file(root, relative), metadata, name)
            results.append({
                "name": name,
                "vector_path": relative,
                "logical_size_dp": metadata["logical_size_dp"],
                "vector_status": "PASS",
            })
    paths = [item["vector_path"] for item in results]
    if len(paths) != len(set(paths)):
        raise IconAuditError("two assets map to the same vector resource")
    return {
        "status": "PASS",
        "source_package": EXPECTED_PACKAGE,
        "source_split": EXPECTED_SPLIT,
        "widget_icons_validated": EXPECTED_WIDGET_COUNT,
        "external_icons_validated": EXPECTED_EXTERNAL_COUNT,
        "reaction_icons_validated": EXPECTED_GROUPS["reaction_icons"],
        "onboarding_icons_validated": EXPECTED_GROUPS["onboarding_icons"],
        "subagent_icons_validated": EXPECTED_GROUPS["subagent_icons"],
        "utility_icons_validated": EXPECTED_GROUPS["utility_icons"],
        "health_icons_validated": EXPECTED_GROUPS["health_icons"],
        "health_illustrations_validated": EXPECTED_GROUPS["health_illustrations"],
        "framework_ui_icons_validated": EXPECTED_GROUPS["framework_ui_icons"],
        "total_vectors_validated": len(results),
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
