#!/usr/bin/env python3
"""Validate Android string resource parity, branding and printf placeholders."""
from __future__ import annotations

import argparse
import json
import re
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from typing import Any

PLACEHOLDER = re.compile(r"%(?:\d+\$)?[sdif]")
REQUIRED_BASE_KEYS = {"app_name", "brand_tagline", "welcome_title", "welcome_body", "composer_hint", "send"}


def read_bundle(path: Path) -> tuple[dict[str, str], list[str]]:
    try:
        root = ET.parse(path).getroot()
    except (ET.ParseError, OSError) as exc:
        return {}, [f"{path}: {exc}"]
    if root.tag != "resources":
        return {}, [f"{path}: root element must be resources"]
    values: dict[str, str] = {}
    errors: list[str] = []
    for element in root:
        if element.tag != "string":
            continue
        name = element.attrib.get("name", "")
        if not name:
            errors.append(f"{path}: string resource without a name")
            continue
        if name in values:
            errors.append(f"{path}: duplicate string resource {name}")
            continue
        value = "".join(element.itertext()).strip()
        if not value:
            errors.append(f"{path}: empty string resource {name}")
        values[name] = value
    return values, errors


def validate_resource_root(resource_root: Path) -> dict[str, Any]:
    base_path = resource_root / "values" / "strings.xml"
    if not base_path.is_file():
        return {
            "status": "ERROR", "bundle_count": 0, "languages": [],
            "errors": [f"Missing default bundle: {base_path}"], "warnings": [],
        }

    bundles: dict[str, dict[str, str]] = {}
    errors: list[str] = []
    for path in sorted(resource_root.glob("values*/strings.xml")):
        folder = path.parent.name
        locale = "default" if folder == "values" else folder.removeprefix("values-")
        if locale in bundles:
            errors.append(f"Duplicate locale folder: {locale}")
            continue
        bundle, parse_errors = read_bundle(path)
        bundles[locale] = bundle
        errors.extend(parse_errors)

    base = bundles.get("default", {})
    missing_required = sorted(REQUIRED_BASE_KEYS - set(base))
    if missing_required:
        errors.append(f"Default bundle lacks required keys: {missing_required}")
    if base.get("app_name") != "Chat+":
        errors.append("The independent application label must be exactly Chat+")

    base_keys = set(base)
    placeholders = {key: Counter(PLACEHOLDER.findall(value)) for key, value in base.items()}
    for locale, bundle in bundles.items():
        missing = sorted(base_keys - set(bundle))
        extra = sorted(set(bundle) - base_keys)
        if missing:
            errors.append(f"{locale}: missing resource keys: {missing}")
        if extra:
            errors.append(f"{locale}: unexpected resource keys: {extra}")
        if locale != "default" and bundle.get("app_name") != "Chat+":
            errors.append(f"{locale}: app_name must remain Chat+")
        for key in base_keys & set(bundle):
            actual = Counter(PLACEHOLDER.findall(bundle[key]))
            expected = placeholders.get(key, Counter())
            if expected != actual:
                errors.append(f"{locale}: placeholder mismatch in {key}")

    return {
        "status": "ERROR" if errors else "PASS",
        "bundle_count": len(bundles),
        "languages": sorted(bundles),
        "string_count": len(base),
        "errors": errors,
        "warnings": [],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resource_root", type=Path)
    parser.add_argument("--json", dest="json_path", type=Path)
    args = parser.parse_args(argv)
    report = validate_resource_root(args.resource_root)
    output = json.dumps(report, indent=2, ensure_ascii=False) + "\n"
    if args.json_path:
        args.json_path.parent.mkdir(parents=True, exist_ok=True)
        args.json_path.write_text(output, encoding="utf-8")
    else:
        print(output, end="")
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
