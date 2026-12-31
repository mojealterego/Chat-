#!/usr/bin/env python3
"""Deterministyczny generator i walidator SBOM/NOTICE dla Chat+.

SBOM opisuje przypięte komponenty z rejestru integracji. Nie oznacza ich
automatycznie jako skopiowanych do aplikacji: status intake pozostaje
jawną właściwością komponentu.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import sys

PINNING = "docs/przypinanie-wersji.json"
NOTICE = "NOTICE"
SBOM = "sbom/chatplus-sbom.cdx.json"
ALLOWED_LICENSES = {"MIT", "Apache-2.0", "Unlicense"}


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def pins(root: Path) -> list[dict]:
    data = read_json(root / PINNING)
    items = data.get("pozycje", [])
    if not isinstance(items, list):
        raise ValueError("pozycje musi być listą")
    return items


def license_expression(value: str) -> str:
    parts = [part.strip() for part in value.split(" OR ")]
    if not parts or any(part not in ALLOWED_LICENSES for part in parts):
        raise ValueError(f"nieobsługiwana licencja SPDX: {value}")
    return " OR ".join(parts)


def component(pin: dict) -> dict:
    name = pin.get("repo")
    version = pin.get("wersja_commit")
    license_id = license_expression(pin.get("license_id", ""))
    attribution = pin.get("atrybucja_notice", "")
    if not name or not version or not attribution:
        raise ValueError(f"niekompletny wpis komponentu: {name!r}")
    ref = f"github:{name}@{version}"
    return {
        "type": "library",
        "bom-ref": ref,
        "name": name,
        "version": version,
        "scope": "optional",
        "licenses": [{"expression": license_id}],
        "properties": [
            {"name": "chatplus:module", "value": pin["modul"]},
            {"name": "chatplus:wave", "value": str(pin["fala"])},
            {"name": "chatplus:priority", "value": str(pin["prio"])},
            {"name": "chatplus:pin-status", "value": pin["status_przypiecia"]},
            {"name": "chatplus:integration-status", "value": "PINNED_NOT_IMPORTED"},
            {"name": "chatplus:attribution", "value": attribution},
        ],
    }


def generate(root: Path) -> dict:
    items = pins(root)
    if len({item.get("repo") for item in items}) != len(items):
        raise ValueError("duplikat repozytorium w pinningu")
    components = sorted((component(item) for item in items), key=lambda x: x["name"])
    digest = hashlib.sha256(
        json.dumps(components, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    return {
        "bomFormat": "CycloneDX",
        "specVersion": "1.5",
        "serialNumber": f"urn:uuid:{digest[:8]}-{digest[8:12]}-4{digest[13:16]}-{digest[16:20]}-{digest[20:32]}",
        "version": 1,
        "metadata": {
            "component": {
                "type": "application",
                "bom-ref": "chatplus",
                "name": "Chat+",
                "version": "0.2.0",
            },
            "tools": [{"vendor": "mojealterego", "name": "sbom_notice.py", "version": "1"}],
        },
        "components": components,
    }


def render(data: dict) -> str:
    return json.dumps(data, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def validate(root: Path) -> dict:
    items = pins(root)
    expected = generate(root)
    sbom_path = root / SBOM
    notice_path = root / NOTICE
    if not sbom_path.is_file():
        raise ValueError(f"brak {SBOM}")
    if sbom_path.read_text(encoding="utf-8") != render(expected):
        raise ValueError("SBOM jest nieaktualny; uruchom generator")
    if not notice_path.is_file():
        raise ValueError("brak NOTICE")
    sys.path.insert(0, str(root / "chatcore"))
    from pinning import notice
    if notice_path.read_text(encoding="utf-8") != notice(items):
        raise ValueError("NOTICE nie odpowiada pinningowi")
    if len(expected["components"]) != len(items):
        raise ValueError("SBOM nie obejmuje wszystkich pozycji pinningu")
    return {"components": len(items), "format": "CycloneDX 1.5", "status": "PASS"}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args(argv)
    try:
        data = generate(args.root)
        path = args.root / SBOM
        if args.check:
            validate(args.root)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(render(data), encoding="utf-8")
            validate(args.root)
        print(json.dumps({"components": len(data["components"]), "format": "CycloneDX 1.5", "status": "PASS"}))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"SBOM/NOTICE error: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
