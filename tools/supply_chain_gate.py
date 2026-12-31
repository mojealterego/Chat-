#!/usr/bin/env python3
"""Fail-closed supply-chain gate for pinned build inputs.

The normal gate validates declarations, exact versions, wrapper checksum and
manifest coverage. ``--strict`` additionally requires resolved artifact
checksums/signatures; unresolved Maven/Gradle artifacts remain a visible
blocker rather than being silently accepted.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

try:
    from tools.omega_supply_chain import verify_lock
except ImportError:  # pragma: no cover
    from omega_supply_chain import verify_lock

MANIFEST = "supply-chain/dependencies.json"
OMEGA_LOCK = "supply-chain/omega-lock.json"
WRAPPER = "gradle/wrapper/gradle-wrapper.properties"
COORDINATE = re.compile(r'(?P<scope>implementation|api|testImplementation|debugImplementation|runtimeOnly)\("(?P<coordinate>[^"()]+)"\)')
PLATFORM = re.compile(r'implementation\(platform\("(?P<coordinate>[^"()]+)"\)\)')
PLUGIN = re.compile(r'id\("(?P<id>[^"()]+)"\) version "(?P<version>[^"()]+)"')


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def declared_dependencies(root: Path) -> list[dict]:
    result = []
    files = sorted(root.glob("**/*.gradle.kts"))
    for path in files:
        text = path.read_text(encoding="utf-8")
        project = path.relative_to(root).as_posix()
        for match in PLUGIN.finditer(text):
            result.append({"project": project, "kind": "plugin",
                           "coordinate": match.group("id"),
                           "declared_version": match.group("version")})
        for match in PLATFORM.finditer(text):
            value = match.group("coordinate")
            parts = value.split(":")
            if len(parts) != 3 or any(not part for part in parts):
                raise ValueError(f"niepoprawny BOM w {project}: {value}")
            result.append({"project": project, "kind": "platform",
                           "coordinate": ":".join(parts[:2]),
                           "declared_version": parts[2]})
        for match in COORDINATE.finditer(text):
            value = match.group("coordinate")
            parts = value.split(":")
            if len(parts) == 3:
                version = parts[2]
                coordinate = ":".join(parts[:2])
            elif len(parts) == 2:
                coordinate, version = value, "managed-by-bom"
            else:
                raise ValueError(f"niepoprawna zależność w {project}: {value}")
            result.append({"project": project, "kind": match.group("scope"),
                           "coordinate": coordinate, "declared_version": version})
    return result


def wrapper(root: Path) -> dict:
    props = (root / WRAPPER).read_text(encoding="utf-8").splitlines()
    values = dict(line.split("=", 1) for line in props if "=" in line)
    url = values.get("distributionUrl", "").replace("\\:", ":")
    if not url.startswith("https://"):
        raise ValueError("Gradle wrapper musi używać HTTPS")
    version_match = re.search(r"gradle-([0-9][0-9A-Za-z.\-]*)-(?:bin|all)\.zip", url)
    if not version_match:
        raise ValueError("nie można ustalić wersji Gradle wrappera")
    checksum = values.get("distributionSha256Sum", "")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", checksum):
        raise ValueError("brak poprawnego distributionSha256Sum")
    return {"url": url, "version": version_match.group(1), "sha256": checksum.lower()}


def validate(root: Path, strict: bool = False) -> dict:
    data = load_json(root / MANIFEST)
    if data.get("schema") != 1:
        raise ValueError("nieobsługiwany schema supply-chain")
    actual = declared_dependencies(root)
    expected = data.get("dependencies", [])
    key = lambda item: (item["project"], item["kind"], item["coordinate"], item["declared_version"])
    if sorted(map(key, actual)) != sorted(map(key, expected)):
        raise ValueError("manifest zależności nie odpowiada plikom Gradle")
    wrapper_data = wrapper(root)
    if data.get("wrapper") != wrapper_data:
        raise ValueError("manifest wrappera nie odpowiada gradle-wrapper.properties")
    if any(not item.get("verification_status") for item in expected):
        raise ValueError("brak verification_status przy zależności")
    omega_lock = verify_lock(load_json(root / OMEGA_LOCK))
    def verified(item: dict) -> bool:
        if (item.get("resolved_verification_status") == "VERIFIED" and
                re.fullmatch(r"[0-9a-f]{64}", item.get("resolved_sha256", ""))):
            return True
        if item.get("verification_status") == "VERIFIED":
            return bool(re.fullmatch(r"[0-9a-f]{64}", item.get("sha256", "")))
        if item.get("declared_version") == "managed-by-bom":
            return (item.get("resolved_verification_status") == "VERIFIED" and
                    bool(re.fullmatch(r"[0-9a-f]{64}", item.get("resolved_sha256", ""))))
        return False
    unresolved = [item for item in expected if not verified(item)]
    if strict and unresolved:
        raise ValueError(f"{len(unresolved)} zależności bez zweryfikowanego checksum/signature")
    return {"declared_dependencies": len(actual), "omega_lock_artifacts": omega_lock["artifacts"],
            "unresolved": len(unresolved), "wrapper": wrapper_data["version"],
            "status": "PASS" if not strict or not unresolved else "FAIL"}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--strict", action="store_true")
    args = parser.parse_args(argv)
    try:
        print(json.dumps(validate(args.root, args.strict), sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(f"Supply-chain error: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
