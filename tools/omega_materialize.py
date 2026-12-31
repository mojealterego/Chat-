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
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

from omega_repositories import OmegaRepositoryChain
from omega_supply_chain import (MAX_ARTIFACT_BYTES, ArtifactCoordinate,
                                OmegaArtifactStore, SupplyChainError,
                                sha256_bytes, sha512_bytes,
                                verify_pgp_signature)

HEX64 = re.compile(r"[0-9a-fA-F]{64}")
HEX128 = re.compile(r"[0-9a-fA-F]{128}")
FULL_FINGERPRINTS = {
    "junit": "FF6E2C001948C5F2F38B0CC385911F425EC61B51",
    "kotlin": "6F538074CCEBF35F28AF9B066A0975F8B1127B83",
}


def artifact_extension(coordinate: ArtifactCoordinate) -> str:
    if coordinate.extension == "plugin" or coordinate.name.endswith("compose-bom"):
        return "pom"
    if coordinate.group.startswith("androidx"):
        return "aar"
    return "jar"


def material_coordinate(coordinate: ArtifactCoordinate) -> ArtifactCoordinate:
    if coordinate.extension == "plugin":
        if coordinate.name == "com.android.application":
            return ArtifactCoordinate("com.android.tools.build", "gradle",
                                      coordinate.version)
        if coordinate.name == "org.jetbrains.kotlin.android":
            return ArtifactCoordinate("org.jetbrains.kotlin", "kotlin-gradle-plugin",
                                      coordinate.version)
        if coordinate.name == "org.jetbrains.kotlin.plugin.compose":
            return ArtifactCoordinate("org.jetbrains.kotlin",
                                      "compose-compiler-gradle-plugin",
                                      coordinate.version)
        raise SupplyChainError(f"brak mapowania implementacji pluginu {coordinate}")
    return ArtifactCoordinate(coordinate.group, coordinate.name, coordinate.version,
                              coordinate.classifier, artifact_extension(coordinate))


def signature_key_for(coordinate: ArtifactCoordinate) -> tuple[Path, str] | None:
    if coordinate.group == "junit":
        return (Path(__file__).resolve().parents[1] /
                "supply-chain/keys/junit-marc-philipp.asc", FULL_FINGERPRINTS["junit"])
    if coordinate.group == "org.jetbrains.kotlin":
        return (Path(__file__).resolve().parents[1] /
                "supply-chain/keys/kotlin-jetbrains.asc", FULL_FINGERPRINTS["kotlin"])
    return None


def _pom_dependencies(data: bytes) -> dict[tuple[str, str], str]:
    root = ET.fromstring(data)
    namespace = {"m": root.tag.split("}")[0].strip("{")}
    result = {}
    dependencies = root.find("m:dependencyManagement/m:dependencies", namespace)
    for dependency in list(dependencies) if dependencies is not None else []:
        def value(name: str) -> str:
            node = dependency.find("m:" + name, namespace)
            return (node.text or "").strip() if node is not None else ""
        group = value("groupId")
        artifact = value("artifactId")
        version = value("version")
        if group and artifact and version and "$" not in version:
            result[(group, artifact)] = version
    return result


def resolve_bom_dependencies(root: Path, lock: dict) -> list[dict]:
    """Resolve managed declarations using the BOM selected in each Gradle project."""
    manifest = json.loads((root / "supply-chain/dependencies.json").read_text(encoding="utf-8"))
    records = {record["coordinate"]: record for record in lock.get("artifacts", [])}
    store = OmegaArtifactStore(root / "supply-chain/store")
    boms = {}
    for item in manifest.get("dependencies", []):
        if item.get("kind") == "platform":
            boms[item["project"]] = f'{item["coordinate"]}:{item["declared_version"]}'
    resolved = []
    for item in manifest.get("dependencies", []):
        if item.get("declared_version") != "managed-by-bom":
            continue
        bom_coordinate = boms.get(item["project"])
        bom_record = records.get(bom_coordinate or "")
        if not bom_record or bom_record.get("verification_status") != "VERIFIED":
            continue
        try:
            bom_path = store.path_for(bom_record["sha256"])
            if bom_path.is_file():
                data = bom_path.read_bytes()
            else:
                data = download(bom_record["artifact_url"], 20.0)
                if sha256_bytes(data) != bom_record["sha256"]:
                    continue
            versions = _pom_dependencies(data)
        except (OSError, ET.ParseError, KeyError, TypeError):
            continue
        group, artifact = item["coordinate"].split(":", 1)
        version = versions.get((group, artifact))
        if version:
            resolved.append({
                "project": item["project"],
                "coordinate": f"{item['coordinate']}:{version}",
                "declared_coordinate": f"{item['coordinate']}:managed-by-bom",
                "bom": bom_coordinate,
            })
    return resolved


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
    records = list(lock.get("artifacts", []))
    resolved_boms = resolve_bom_dependencies(root, lock)
    existing = {record["coordinate"] for record in records}
    for resolution in resolved_boms:
        if resolution["coordinate"] in existing:
            continue
        concrete = ArtifactCoordinate.parse(resolution["coordinate"])
        records.append({
            "coordinate": str(concrete),
            "size": None,
            "sha256": None,
            "urls": [chain.select(concrete).base_url],
            "verification_status": "UNRESOLVED",
            "signature_status": "NOT_RUN",
            "source": "resolved from verified Compose BOM",
        })
        existing.add(resolution["coordinate"])

    def process(record: dict) -> tuple[dict, dict]:
        coordinate = ArtifactCoordinate.parse(record["coordinate"])
        item = {"coordinate": str(coordinate), "status": "UNRESOLVED"}
        if coordinate.version == "managed-by-bom":
            item.update({"status": "VIRTUAL", "reason": "version supplied by BOM"})
            return record, item
        concrete = material_coordinate(coordinate)
        url = chain.artifact_url(concrete)
        item.update({"url": url, "extension": concrete.extension,
                     "resolved_artifact_coordinate": str(concrete)})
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
                               "artifact_url": url, "artifact_extension": concrete.extension,
                               "resolved_artifact_coordinate": str(concrete)})
                store.put(data, record)
                item["status"] = "VERIFIED"
            else:
                key = signature_key_for(concrete)
                if key:
                    signature_url = url + ".asc"
                    signature_data = download(signature_url, timeout)
                    with tempfile.NamedTemporaryFile(prefix="omega-artifact-", delete=True) as artifact, \
                            tempfile.NamedTemporaryFile(prefix="omega-signature-", delete=True) as signature:
                        artifact.write(data)
                        artifact.flush()
                        signature.write(signature_data)
                        signature.flush()
                        verify_pgp_signature(Path(artifact.name), Path(signature.name), key[0], key[1])
                    record.update({"size": len(data), "sha256": item["sha256"],
                                   "sha512": item["sha512"],
                                   "verification_status": "VERIFIED",
                                   "signature_status": "VERIFIED",
                                   "verification_method": "detached-pgp-signature",
                                   "signature_source": signature_url,
                                   "signer_fingerprint": key[1],
                                   "artifact_url": url, "artifact_extension": concrete.extension,
                                   "resolved_artifact_coordinate": str(concrete)})
                    store.put(data, record)
                    item.update({"status": "VERIFIED", "signature_status": "VERIFIED",
                                 "signature_source": signature_url,
                                 "signer_fingerprint": key[1]})
                else:
                    item["reason"] = "brak oficjalnego SHA-256 sidecar i zaufanego podpisu PGP"
        except (OSError, urllib.error.URLError, SupplyChainError) as exc:
            item["reason"] = str(exc)
        return record, item

    with ThreadPoolExecutor(max_workers=min(8, len(records) or 1)) as pool:
        futures = [pool.submit(process, record) for record in records]
        for future in as_completed(futures):
            record, item = future.result()
            report.append(item)
    lock["artifacts"] = records
    by_coordinate = {record["coordinate"]: record for record in records}
    manifest_path = root / "supply-chain/dependencies.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for dependency in manifest.get("dependencies", []):
        if dependency.get("declared_version") == "managed-by-bom":
            match = next((item for item in resolved_boms
                          if item["project"] == dependency["project"] and
                          item["declared_coordinate"] ==
                          f'{dependency["coordinate"]}:managed-by-bom'), None)
            resolved = by_coordinate.get(match["coordinate"]) if match else None
        else:
            key = (f'plugin:{dependency["coordinate"]}:{dependency["declared_version"]}'
                   if dependency.get("kind") == "plugin" else
                   f'{dependency["coordinate"]}:{dependency["declared_version"]}')
            match = None
            resolved = by_coordinate.get(key)
        if resolved and resolved.get("verification_status") == "VERIFIED":
            dependency.update({
                "resolved_coordinate": resolved.get("resolved_artifact_coordinate",
                                                     match["coordinate"] if match else key),
                "resolved_version": (match["coordinate"].rsplit(":", 1)[1]
                                     if match else dependency["declared_version"]),
                "resolved_sha256": resolved["sha256"],
                "resolved_sha512": resolved.get("sha512"),
                "resolved_size": resolved["size"],
                "resolved_verification_status": "VERIFIED",
                "resolved_signature_status": resolved["signature_status"],
                "resolved_checksum_source": (resolved.get("checksum_source") or
                                             resolved.get("signature_source")),
                "resolved_artifact_extension": resolved["artifact_extension"],
                "bom_source": match["bom"] if match else None,
            })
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
            "bom_resolved": len(resolved_boms),
        },
    }
    (root / "supply-chain/omega-materialization.json").write_text(
        json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8")
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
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
