#!/usr/bin/env python3
"""Materialize exact Omega lock entries with fail-closed verification.

The command is intentionally separate from Gradle. It resolves only the
coordinates already present in omega-lock.json, downloads the correct Maven
artifact type (AAR/JAR/POM), verifies an official SHA-256 sidecar when one is
published, and writes verified bytes to the content-addressed store. A
download without an authoritative digest is reported, but never promoted to
VERIFIED.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from omega_repositories import OmegaRepositoryChain
from omega_supply_chain import (MAX_ARTIFACT_BYTES, ArtifactCoordinate,
                                OmegaArtifactStore, SupplyChainError,
                                sha256_bytes, sha512_bytes)

HEX64 = re.compile(r"[0-9a-fA-F]{64}")
HEX128 = re.compile(r"[0-9a-fA-F]{128}")


def artifact_extension(coordinate: ArtifactCoordinate) -> str:
    if coordinate.extension == "plugin" or coordinate.name.endswith("compose-bom"):
        return "pom"
    if coordinate.group.startswith("androidx"):
        return "aar"
    return "jar"


def material_coordinate(coordinate: ArtifactCoordinate) -> ArtifactCoordinate:
    return ArtifactCoordinate(coordinate.group, coordinate.name, coordinate.version,
                              coordinate.classifier, artifact_extension(coordinate))


def read_sidecar(url: str, pattern: re.Pattern[str], timeout: float) -> str | None:
    try:
        result = subprocess.run(
            ["curl", "--fail", "--silent", "--show-error", "--location",
             "--proto", "=https", "--tlsv1.2", "--max-time", str(timeout), url],
            check=True, capture_output=True, timeout=timeout + 2)
        value = result.stdout[:4096].decode("ascii", errors="ignore")
    except (OSError, UnicodeError, subprocess.SubprocessError):
        return None
    match = pattern.search(value)
    return match.group(0).lower() if match else None


def download(url: str, timeout: float) -> bytes:
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        raise SupplyChainError("repozytorium artefaktów musi używać HTTPS")
    with tempfile.NamedTemporaryFile(prefix="omega-download-", delete=True) as target:
        try:
            result = subprocess.run(
                ["curl", "--fail", "--silent", "--show-error", "--location",
                 "--proto", "=https", "--tlsv1.2", "--max-time", str(timeout),
                 "--output", target.name, "--write-out", "%{url_effective}", url],
                check=True, capture_output=True, timeout=timeout + 2)
        except subprocess.CalledProcessError as exc:
            raise SupplyChainError(exc.stderr.decode("utf-8", errors="replace")[:300]) from exc
        except subprocess.TimeoutExpired as exc:
            raise SupplyChainError("pobieranie przekroczyło timeout") from exc
        final = urllib.parse.urlparse(result.stdout.decode("utf-8", errors="replace"))
        if final.hostname != parsed.hostname:
            raise SupplyChainError("redirect do nieautoryzowanego hosta")
        target.seek(0)
        data = target.read(MAX_ARTIFACT_BYTES + 1)
    if len(data) > MAX_ARTIFACT_BYTES:
        raise SupplyChainError("artefakt przekracza limit rozmiaru")
    return data


def materialize(root: Path, timeout: float = 20.0) -> dict:
    lock_path = root / "supply-chain/omega-lock.json"
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    chain = OmegaRepositoryChain()
    store = OmegaArtifactStore(root / "supply-chain/store")
    report = []
    records = lock.get("artifacts", [])

    def process(record: dict) -> tuple[dict, dict]:
        coordinate = ArtifactCoordinate.parse(record["coordinate"])
        item = {"coordinate": str(coordinate), "status": "UNRESOLVED"}
        if coordinate.version == "managed-by-bom":
            item.update({"status": "VIRTUAL", "reason": "version supplied by BOM"})
            return record, item
        concrete = material_coordinate(coordinate)
        url = chain.artifact_url(coordinate) if coordinate.extension == "plugin" else chain.artifact_url(concrete)
        item.update({"url": url, "extension": concrete.extension})
        try:
            data = download(url, timeout)
            item.update({"size": len(data), "sha256": sha256_bytes(data),
                         "sha512": sha512_bytes(data)})
            official_sha256 = read_sidecar(url + ".sha256", HEX64, timeout)
            official_sha512 = read_sidecar(url + ".sha512", HEX128, timeout)
            item["checksum_sources"] = ([url + ".sha256"] if official_sha256 else []) + \
                ([url + ".sha512"] if official_sha512 else [])
            if official_sha256 and official_sha256 != item["sha256"]:
                raise SupplyChainError("oficjalny SHA-256 sidecar nie zgadza się z artefaktem")
            if official_sha512 and official_sha512 != item["sha512"]:
                raise SupplyChainError("oficjalny SHA-512 sidecar nie zgadza się z artefaktem")
            if official_sha256:
                record.update({"size": len(data), "sha256": item["sha256"],
                               "sha512": item["sha512"],
                               "verification_status": "VERIFIED",
                               "signature_status": "NOT_REQUIRED",
                               "verification_method": "official-sha256-sidecar",
                               "checksum_source": url + ".sha256",
                               "artifact_url": url, "artifact_extension": concrete.extension})
                store.put(data, record)
                item["status"] = "VERIFIED"
            else:
                item["reason"] = "brak oficjalnego SHA-256 sidecar; podpis wymaga zaufanego klucza"
        except (OSError, urllib.error.URLError, SupplyChainError) as exc:
            item["reason"] = str(exc)
        return record, item

    with ThreadPoolExecutor(max_workers=min(8, len(records) or 1)) as pool:
        futures = [pool.submit(process, record) for record in records]
        for future in as_completed(futures):
            record, item = future.result()
            report.append(item)
    report.sort(key=lambda item: item["coordinate"])
    output = {
        "schema": 1,
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "artifacts": report,
        "counts": {
            "total": len(report),
            "verified": sum(x["status"] == "VERIFIED" for x in report),
            "virtual": sum(x["status"] == "VIRTUAL" for x in report),
            "unresolved": sum(x["status"] == "UNRESOLVED" for x in report),
            "downloaded": sum("size" in x for x in report),
        },
    }
    (root / "supply-chain/omega-materialization.json").write_text(
        json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8")
    lock_path.write_text(json.dumps(lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return output


def main(argv=None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--timeout", type=float, default=20.0)
    args = parser.parse_args(argv)
    try:
        result = materialize(args.root, args.timeout)
        print(json.dumps(result["counts"], sort_keys=True))
        return 0
    except (OSError, ValueError, KeyError, TypeError, SupplyChainError) as exc:
        print(f"Omega materialize error: {exc}")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
