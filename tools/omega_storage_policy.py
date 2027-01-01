#!/usr/bin/env python3
"""Fail-closed audit for repository storage, retention and Git LFS policy."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POLICY_PATH = ROOT / "supply-chain/storage-policy.json"


class StoragePolicyError(RuntimeError):
    pass


def load_policy(root: Path = ROOT) -> dict:
    path = root / "supply-chain/storage-policy.json"
    policy = json.loads(path.read_text(encoding="utf-8"))
    if policy.get("schema") != 1 or policy.get("format") != "omega-storage-policy-v1":
        raise StoragePolicyError("nieobsługiwany format polityki magazynowania")
    repository = policy.get("repository", {})
    for key in ("tracked_file_max_bytes", "tracked_total_max_bytes", "lfs_pointer_max_bytes", "lfs_threshold_bytes"):
        if type(repository.get(key)) is not int or repository[key] <= 0:
            raise StoragePolicyError(f"nieprawidłowy limit: {key}")
    lfs = policy.get("lfs", {})
    if lfs.get("pointer_version") != 1 or type(lfs.get("max_pointer_bytes")) is not int:
        raise StoragePolicyError("nieprawidłowa polityka LFS")
    for name, record in policy.get("retention", {}).items():
        if record.get("class") not in {"immutable", "rebuildable", "review"}:
            raise StoragePolicyError(f"retencja {name}: nieznana klasa")
        if record.get("days") is not None and (type(record["days"]) is not int or record["days"] <= 0):
            raise StoragePolicyError(f"retencja {name}: dni muszą być dodatnią liczbą lub null")
    return policy


def tracked_files(root: Path) -> list[Path]:
    result = subprocess.run(["git", "-C", str(root), "ls-files", "-z"], check=True, capture_output=True)
    return [root / item for item in result.stdout.decode().split("\0") if item]


def is_lfs_pointer(path: Path, max_bytes: int) -> bool:
    if not path.is_file() or path.stat().st_size > max_bytes:
        return False
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return False
    lines = text.splitlines()
    return (
        len(lines) == 3
        and lines[0] == "version https://git-lfs.github.com/spec/v1"
        and lines[1].startswith("oid sha256:")
        and len(lines[1].split(":", 1)[1]) == 64
        and lines[2].startswith("size ")
        and lines[2][5:].isdigit()
    )


def audit(root: Path = ROOT) -> dict:
    policy = load_policy(root)
    files = tracked_files(root)
    max_file = policy["repository"]["tracked_file_max_bytes"]
    forbidden = set(policy["repository"]["forbidden_tracked_extensions"])
    lfs_extensions = set(policy["lfs"]["required_for_extensions"])
    violations: list[str] = []
    inventory = []
    total = 0
    for path in files:
        if not path.exists():
            violations.append(f"tracked file missing: {path.relative_to(root)}")
            continue
        size = path.stat().st_size
        total += size
        suffix = path.suffix.lower()
        pointer = is_lfs_pointer(path, policy["lfs"]["max_pointer_bytes"])
        if size > max_file and not pointer:
            violations.append(f"tracked file exceeds limit without LFS pointer: {path.relative_to(root)} ({size})")
        if suffix in forbidden and not pointer:
            violations.append(f"forbidden binary tracked outside LFS: {path.relative_to(root)}")
        if suffix in lfs_extensions and size >= policy["repository"]["lfs_threshold_bytes"] and not pointer:
            violations.append(f"large LFS candidate is not a pointer: {path.relative_to(root)}")
        inventory.append({"path": str(path.relative_to(root)), "bytes": size, "lfs_pointer": pointer})
    if total > policy["repository"]["tracked_total_max_bytes"]:
        violations.append(f"tracked total exceeds limit: {total}")
    return {"format": "omega-storage-audit-v1", "tracked_files": len(files), "tracked_bytes": total,
            "max_tracked_file_bytes": max_file, "inventory": inventory, "violations": violations,
            "status": "PASS" if not violations else "FAIL"}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("validate", "audit"))
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        report = audit(ROOT)
    except (StoragePolicyError, subprocess.CalledProcessError, OSError, json.JSONDecodeError) as exc:
        print(f"OMEGA STORAGE POLICY FAIL: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))
    else:
        print(f"OMEGA STORAGE POLICY {report['status']}: {report['tracked_files']} tracked files, {report['tracked_bytes']} bytes")
        for violation in report["violations"]:
            print(f"- {violation}", file=sys.stderr)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
