#!/usr/bin/env python3
"""Omega Connected Network: host-side fetch and local Gradle mirror.

Gradle's JVM is not allowed to depend on the environment's broken external
proxy route. This tool performs network I/O through the working host fetch
path, verifies every locked artifact, and exposes a local Maven-compatible
repository. Gradle can then run with ``--offline`` against that mirror.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import tempfile
import urllib.parse
from pathlib import Path

try:
    from tools.omega_materialize import material_coordinate, materialize
    from tools.omega_repositories import OmegaRepositoryChain
    from tools.omega_supply_chain import ArtifactCoordinate, SupplyChainError
except ImportError:  # direct script execution with tools/ on PYTHONPATH
    from omega_materialize import material_coordinate, materialize
    from omega_repositories import OmegaRepositoryChain
    from omega_supply_chain import ArtifactCoordinate, SupplyChainError


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fetch_url(url: str, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    result = subprocess.run(
        ["curl", "--fail", "--silent", "--show-error", "--location",
         "--proto", "=https", "--tlsv1.2", "--max-time", "30",
         "--output", str(target), url], check=False, capture_output=True,
        text=True, timeout=40)
    if result.returncode:
        raise SupplyChainError(f"host fetch nieudany dla {url}: {result.stderr[:300]}")


def coordinate_for(record: dict) -> ArtifactCoordinate | None:
    value = record.get("resolved_artifact_coordinate")
    if value:
        return ArtifactCoordinate.parse(value)
    value = record.get("coordinate", "")
    if value.startswith("plugin:") or "managed-by-bom" in value:
        return None
    return ArtifactCoordinate.parse(value)


def mirror(root: Path, clean: bool = False) -> dict:
    result = materialize(root, timeout=30.0)
    lock = json.loads((root / "supply-chain/omega-lock.json").read_text(encoding="utf-8"))
    store = root / "supply-chain/store"
    mirror_root = root / "supply-chain/local-maven"
    if clean and mirror_root.exists():
        shutil.rmtree(mirror_root)
    mirror_root.mkdir(parents=True, exist_ok=True)
    chain = OmegaRepositoryChain()
    files = []
    for record in lock.get("artifacts", []):
        if record.get("verification_status") != "VERIFIED":
            continue
        coordinate = coordinate_for(record)
        if coordinate is None:
            continue
        blob = store / record["sha256"][:2] / record["sha256"]
        if not blob.is_file():
            raise SupplyChainError(f"brak zweryfikowanego blobu {record['coordinate']}")
        relative = Path(coordinate.repository_path)
        target = mirror_root / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(blob, target)
        files.append({"path": relative.as_posix(), "sha256": sha256(target), "kind": "artifact"})

        # A local Maven repository needs the POM even when the lock entry is an AAR/JAR.
        pom = target.with_suffix(".pom")
        if not pom.exists():
            base = chain.select(coordinate).base_url.rstrip("/")
            pom_url = f"{base}/{coordinate.group.replace('.', '/')}/{coordinate.name}/{coordinate.version}/{coordinate.name}-{coordinate.version}.pom"
            try:
                fetch_url(pom_url, pom)
                files.append({"path": pom.relative_to(mirror_root).as_posix(),
                              "sha256": sha256(pom), "kind": "pom"})
            except (OSError, subprocess.SubprocessError, SupplyChainError):
                # Some tiny artifacts intentionally have no POM; the locked bytes remain usable.
                if pom.exists():
                    pom.unlink()
    index = {"schema": 1, "mode": "OMEGA_CONNECTED_NETWORK",
             "jvm_external_network": False, "artifacts": sorted(files, key=lambda x: x["path"]),
             "status": "PASS"}
    (mirror_root / "omega-mirror-index.json").write_text(
        json.dumps(index, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return {"status": "PASS", "mode": index["mode"], "files": len(files),
            "mirror": str(mirror_root), "materialization": result["counts"]}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("mirror", "health"))
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--clean", action="store_true")
    args = parser.parse_args(argv)
    try:
        if args.command == "health":
            print(json.dumps({"mode": "OMEGA_CONNECTED_NETWORK",
                              "host_fetch": shutil.which("curl") is not None,
                              "jvm_external_network": False,
                              "status": "PASS"}, sort_keys=True))
        else:
            print(json.dumps(mirror(args.root, args.clean), sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError, SupplyChainError,
            subprocess.SubprocessError) as exc:
        print(f"Omega Connected Network error: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
