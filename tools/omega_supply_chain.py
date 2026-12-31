#!/usr/bin/env python3
"""Omega Supply-Chain: offline-first Maven/Google Maven/Plugin Portal equivalent.

The module is intentionally provider-neutral. Repositories are only transport
sources; the lockfile, content-addressed store and cryptographic checks are the
source of truth. No artifact is usable before its exact bytes satisfy the
recorded lock entry.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

HEX64 = re.compile(r"[0-9a-f]{64}")
MAX_ARTIFACT_BYTES = 2 * 1024 * 1024 * 1024


class SupplyChainError(ValueError):
    pass


def canonical_json(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":")) + "\n").encode("utf-8")


def sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def sha512_bytes(value: bytes) -> str:
    return hashlib.sha512(value).hexdigest()


@dataclass(frozen=True)
class ArtifactCoordinate:
    group: str
    name: str
    version: str
    classifier: str = ""
    extension: str = "jar"

    @classmethod
    def parse(cls, value: str) -> "ArtifactCoordinate":
        if value.startswith("plugin:"):
            parts = value.split(":")
            if len(parts) != 3 or not parts[1] or not parts[2]:
                raise SupplyChainError(f"niepoprawny plugin coordinate: {value}")
            return cls("plugin", parts[1], parts[2], extension="plugin")
        if "@" in value:
            value, extension = value.rsplit("@", 1)
        else:
            extension = "jar"
        parts = value.split(":")
        if len(parts) not in (3, 4) or any(not part for part in parts):
            raise SupplyChainError(f"niepoprawny coordinate: {value}")
        return cls(*parts[:3], classifier=parts[3] if len(parts) == 4 else "",
                   extension=extension)

    def __str__(self) -> str:
        if self.extension == "plugin":
            return f"plugin:{self.name}:{self.version}"
        base = f"{self.group}:{self.name}:{self.version}"
        if self.classifier:
            base += f":{self.classifier}"
        return f"{base}@{self.extension}" if self.extension != "jar" else base

    @property
    def repository_path(self) -> str:
        if self.extension == "plugin":
            raise SupplyChainError("plugin marker wymaga mapowania Plugin Portal")
        filename = f"{self.name}-{self.version}"
        if self.classifier:
            filename += f"-{self.classifier}"
        return f"{self.group.replace('.', '/')}/{self.name}/{self.version}/{filename}.{self.extension}"


def _digest(value: str, label: str) -> str:
    if not isinstance(value, str) or not HEX64.fullmatch(value.lower()):
        raise SupplyChainError(f"{label} musi być SHA-256 zapisanym małymi literami")
    return value.lower()


def verify_bytes(data: bytes, record: dict) -> None:
    expected_size = record.get("size")
    if type(expected_size) is not int or expected_size < 0:
        raise SupplyChainError("brak poprawnego size w lockfile")
    if len(data) != expected_size:
        raise SupplyChainError("rozmiar artefaktu nie zgadza się z lockfile")
    expected_sha = _digest(record.get("sha256"), "sha256")
    if sha256_bytes(data) != expected_sha:
        raise SupplyChainError("SHA-256 artefaktu nie zgadza się z lockfile")
    sha512 = record.get("sha512")
    if sha512 is not None and (not isinstance(sha512, str) or
                               not re.fullmatch(r"[0-9a-f]{128}", sha512)):
        raise SupplyChainError("sha512 ma niepoprawny format")
    if sha512 is not None and sha512_bytes(data) != sha512:
        raise SupplyChainError("SHA-512 artefaktu nie zgadza się z lockfile")


def verify_openssl_signature(data_path: Path, signature_path: Path,
                             public_key_path: Path) -> None:
    """Verify detached RSA/ECDSA signature without shell interpolation."""
    command = ["openssl", "dgst", "-sha256", "-verify", str(public_key_path),
               "-signature", str(signature_path), str(data_path)]
    try:
        result = subprocess.run(command, check=False, capture_output=True,
                                text=True, timeout=15)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise SupplyChainError(f"weryfikacja podpisu niedostępna: {exc}") from exc
    if result.returncode != 0 or "Verified OK" not in result.stdout:
        raise SupplyChainError("podpis artefaktu jest niepoprawny")


def verify_pgp_signature(data_path: Path, signature_path: Path,
                         public_key_path: Path, fingerprint: str) -> None:
    """Verify a detached OpenPGP signature against one pinned full fingerprint."""
    if not re.fullmatch(r"[0-9A-Fa-f]{40}", fingerprint):
        raise SupplyChainError("fingerprint klucza PGP musi mieć 40 znaków")
    with tempfile.TemporaryDirectory(prefix="omega-gnupg-") as home:
        env = dict(os.environ)
        env["GNUPGHOME"] = home
        try:
            imported = subprocess.run(
                ["gpg", "--batch", "--no-autostart", "--import", str(public_key_path)],
                check=False, capture_output=True, text=True, env=env, timeout=15)
            listed = subprocess.run(
                ["gpg", "--batch", "--no-autostart", "--with-colons",
                 "--fingerprint", fingerprint], check=False, capture_output=True,
                text=True, env=env, timeout=15)
            if imported.returncode not in {0, 2} or fingerprint.upper() not in listed.stdout.upper():
                raise SupplyChainError("nie udało się zaimportować przypiętego klucza PGP")
            result = subprocess.run(
                ["gpg", "--batch", "--no-autostart", "--status-fd", "1", "--verify",
                 str(signature_path), str(data_path)],
                check=False, capture_output=True, text=True, env=env, timeout=15)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise SupplyChainError(f"weryfikacja PGP niedostępna: {exc}") from exc
    expected = fingerprint.lower()
    valid = any(line.startswith("[GNUPG:] VALIDSIG ") and
                line.split()[2].lower() == expected
                for line in result.stdout.splitlines())
    if result.returncode != 0 or not valid:
        raise SupplyChainError("podpis PGP jest niepoprawny albo pochodzi z innego klucza")


class OmegaArtifactStore:
    """Content-addressed, atomic, no-overwrite artifact store."""

    def __init__(self, root: Path):
        self.root = root

    def path_for(self, sha256: str) -> Path:
        digest = _digest(sha256, "sha256")
        return self.root / digest[:2] / digest

    def has(self, record: dict) -> bool:
        path = self.path_for(record["sha256"])
        if not path.is_file():
            return False
        try:
            verify_bytes(path.read_bytes(), record)
            return True
        except SupplyChainError:
            return False

    def put(self, data: bytes, record: dict) -> Path:
        verify_bytes(data, record)
        target = self.path_for(record["sha256"])
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.exists():
            if not self.has(record):
                raise SupplyChainError("istniejący blob ma inny content")
            return target
        fd, tmp_name = tempfile.mkstemp(prefix=".omega-", dir=str(target.parent))
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(tmp_name, target)
        finally:
            if os.path.exists(tmp_name):
                os.unlink(tmp_name)
        return target


class OmegaResolver:
    """Resolve only coordinates already present in an exact lockfile."""

    def __init__(self, lock: dict, store: OmegaArtifactStore,
                 timeout: float = 20.0):
        self.lock = lock
        self.store = store
        self.timeout = timeout
        self.records = {item["coordinate"]: item for item in lock.get("artifacts", [])}
        self.repositories = lock.get("repositories", [])

    def resolve(self, coordinate: str, offline: bool = False) -> Path:
        parsed = ArtifactCoordinate.parse(coordinate)
        key = str(parsed)
        record = self.records.get(key)
        if record is None:
            raise SupplyChainError(f"coordinate nie jest przypięty: {key}")
        if record.get("verification_status") != "VERIFIED":
            raise SupplyChainError(f"artefakt nie ma zweryfikowanego lock wpisu: {key}")
        if record.get("artifact_extension") == "virtual":
            raise SupplyChainError(f"coordinate wirtualny nie jest artefaktem: {key}")
        if self.store.has(record):
            return self.store.path_for(record["sha256"])
        if offline:
            raise SupplyChainError(f"brak artefaktu w offline store: {key}")
        urls = [record["artifact_url"]] if record.get("artifact_url") else record.get("urls", [])
        if not urls:
            raise SupplyChainError(f"brak URL artefaktu: {key}")
        last_error = None
        for url in urls:
            try:
                self._download(url, parsed, record)
                return self.store.path_for(record["sha256"])
            except (OSError, urllib.error.URLError, SupplyChainError) as exc:
                last_error = exc
        raise SupplyChainError(f"nie udało się pobrać {key}: {last_error}")

    def _download(self, base_url: str, coordinate: ArtifactCoordinate,
                  record: dict) -> None:
        if base_url.rstrip("/").endswith((".pom", ".jar", ".aar")):
            url = base_url
        else:
            base = base_url.rstrip("/") + "/"
            url = urllib.parse.urljoin(base, coordinate.repository_path)
        parsed = urllib.parse.urlparse(url)
        if parsed.scheme != "https" or not parsed.hostname:
            raise SupplyChainError("repozytorium artefaktów musi używać HTTPS")
        request = urllib.request.Request(url, headers={"Accept": "application/octet-stream"})
        with urllib.request.urlopen(request, timeout=self.timeout) as response:
            final = urllib.parse.urlparse(response.geturl())
            if final.hostname != parsed.hostname:
                raise SupplyChainError("redirect do nieautoryzowanego hosta")
            data = response.read(MAX_ARTIFACT_BYTES + 1)
        self.store.put(data, record)


def verify_lock(lock: dict) -> dict:
    if lock.get("schema") != 1:
        raise SupplyChainError("nieobsługiwany schema Omega lock")
    artifacts = lock.get("artifacts")
    if not isinstance(artifacts, list) or not artifacts:
        raise SupplyChainError("lockfile nie zawiera artefaktów")
    seen = set()
    for record in artifacts:
        coordinate = str(ArtifactCoordinate.parse(record.get("coordinate", "")))
        if coordinate in seen:
            raise SupplyChainError(f"duplikat coordinate: {coordinate}")
        seen.add(coordinate)
        if coordinate != record["coordinate"]:
            raise SupplyChainError("coordinate nie jest kanoniczny")
        if record.get("verification_status") == "VERIFIED":
            _digest(record.get("sha256"), "sha256")
            if type(record.get("size")) is not int or record["size"] < 0:
                raise SupplyChainError("zweryfikowany artefakt musi mieć poprawny size")
            if record.get("sha512") is not None and not re.fullmatch(
                    r"[0-9a-f]{128}", record["sha512"]):
                raise SupplyChainError("sha512 ma niepoprawny format")
            if record.get("artifact_url") and not str(record["artifact_url"]).startswith("https://"):
                raise SupplyChainError("artifact_url musi używać HTTPS")
        elif record.get("sha256") is not None:
            raise SupplyChainError("UNRESOLVED artefakt nie może mieć fikcyjnego sha256")
        if record.get("verification_status") not in {"VERIFIED", "UNRESOLVED"}:
            raise SupplyChainError("nieznany verification_status")
        if record.get("verification_status") == "VERIFIED":
            if record.get("signature_status") not in {"VERIFIED", "NOT_REQUIRED"}:
                raise SupplyChainError("zweryfikowany artefakt musi mieć status podpisu")
    return {"artifacts": len(artifacts),
            "verified": sum(x["verification_status"] == "VERIFIED" for x in artifacts),
            "unresolved": sum(x["verification_status"] != "VERIFIED" for x in artifacts)}
