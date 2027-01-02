"""Provider-neutral GGUF download, storage and import policies.

This module is the host-side reference implementation used by offline tests;
Android adapters must preserve the same fail-closed decisions.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Mapping


class ModelTransferError(RuntimeError):
    pass


SHA256 = re.compile(r"^[0-9a-f]{64}$", re.I)
GGUF_MAGIC = b"GGUF"


@dataclass(frozen=True)
class HttpResponse:
    status: int
    headers: Mapping[str, str]
    body: bytes


@dataclass(frozen=True)
class DownloadMetadata:
    repository: str
    revision: str
    path: str
    size_bytes: int
    sha256: str
    lfs_sha256: str | None
    etag: str | None
    license_id: str
    gated: bool
    private: bool
    downloaded_at_epoch: int

    def __post_init__(self) -> None:
        if not SHA256.fullmatch(self.sha256):
            raise ValueError("manifest wymaga poprawnego SHA-256")
        if self.lfs_sha256 is not None and not SHA256.fullmatch(self.lfs_sha256):
            raise ValueError("manifest ma niepoprawny LFS SHA-256")
        if self.size_bytes <= 0 or not self.repository or not self.revision or not self.path:
            raise ValueError("manifest ma niepełną tożsamość modelu")

    def to_json(self) -> dict:
        return {"schema": 1, "repository": self.repository, "revision": self.revision,
                "path": self.path, "size_bytes": self.size_bytes, "sha256": self.sha256,
                "lfs_sha256": self.lfs_sha256, "etag": self.etag,
                "license": {"id": self.license_id, "gated": self.gated, "private": self.private},
                "downloaded_at_epoch": self.downloaded_at_epoch}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_metadata(metadata: Mapping[str, object]) -> None:
    for key in ("repository", "revision", "path", "license"):
        if key not in metadata:
            raise ModelTransferError(f"brak pola manifestu: {key}")
    if not isinstance(metadata.get("size_bytes"), int) or metadata["size_bytes"] <= 0:
        raise ModelTransferError("manifest wymaga dodatniego rozmiaru")
    if not isinstance(metadata.get("sha256"), str) or not SHA256.fullmatch(metadata["sha256"]):
        raise ModelTransferError("manifest wymaga SHA-256")
    license_info = metadata["license"]
    if not isinstance(license_info, dict) or not license_info.get("id"):
        raise ModelTransferError("manifest wymaga identyfikatora licencji")
    if (license_info.get("gated") or license_info.get("private")) and not license_info.get("accepted"):
        raise ModelTransferError("gated/private model wymaga jawnej akceptacji warunków")


class QuotaStore:
    def __init__(self, root: Path, quota_bytes: int) -> None:
        if quota_bytes <= 0:
            raise ValueError("quota musi być dodatnia")
        self.root, self.quota_bytes = root.resolve(), quota_bytes
        self.root.mkdir(parents=True, exist_ok=True)

    def _safe(self, relative: str) -> Path:
        candidate = (self.root / relative).resolve()
        if candidate != self.root and self.root not in candidate.parents:
            raise ModelTransferError("ścieżka wychodzi poza magazyn modeli")
        return candidate

    def used_bytes(self) -> int:
        return sum(path.stat().st_size for path in self.root.rglob("*") if path.is_file() and not path.is_symlink())

    def ensure_capacity(self, incoming_bytes: int, existing_bytes: int = 0) -> None:
        if incoming_bytes < 0 or existing_bytes < 0 or existing_bytes > incoming_bytes:
            raise ModelTransferError("niepoprawny rozmiar quota")
        if self.used_bytes() + incoming_bytes - existing_bytes > self.quota_bytes:
            raise ModelTransferError("quota magazynu modeli przekroczona")

    def remove_orphans(self, max_age_seconds: int, now: float | None = None) -> list[str]:
        if max_age_seconds < 0:
            raise ValueError("retencja nie może być ujemna")
        now = time.time() if now is None else now
        removed = []
        for path in self.root.rglob("*.gguf.part"):
            if path.is_file() and now - path.stat().st_mtime >= max_age_seconds:
                path.unlink()
                removed.append(str(path.relative_to(self.root)))
        return sorted(removed)

    def delete_model(self, relative: str) -> None:
        path = self._safe(relative)
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ModelTransferError("odmowa usunięcia niebezpiecznego obiektu")
        if path.exists():
            path.unlink()


class ResumableDownloader:
    def __init__(self, store: QuotaStore, opener: Callable[[str, Mapping[str, str]], HttpResponse], retries: int = 3):
        self.store, self.opener, self.retries = store, opener, retries

    def download(self, url: str, relative: str, expected_size: int, expected_sha256: str, etag: str | None = None) -> Path:
        if not SHA256.fullmatch(expected_sha256) or expected_size <= 0:
            raise ModelTransferError("pobieranie wymaga rozmiaru i SHA-256")
        final = self.store._safe(relative)
        partial = final.with_name(final.name + ".part")
        final.parent.mkdir(parents=True, exist_ok=True)
        existing = partial.stat().st_size if partial.exists() else 0
        self.store.ensure_capacity(expected_size, existing)
        headers = {"Accept-Encoding": "identity"}
        if existing:
            headers["Range"] = f"bytes={existing}-"
            if etag:
                headers["If-Range"] = etag
        last_error = None
        for attempt in range(self.retries + 1):
            try:
                response = self.opener(url, headers)
                if response.status not in (200, 206):
                    raise ModelTransferError(f"serwer zwrócił HTTP {response.status}")
                response_etag = response.headers.get("ETag") or response.headers.get("etag")
                if existing and etag and response.status == 206 and response_etag and response_etag != etag:
                    partial.unlink(missing_ok=True)
                    existing = 0
                    headers.pop("Range", None)
                    headers.pop("If-Range", None)
                    continue
                append = existing > 0 and response.status == 206
                if existing > 0 and response.status == 200:
                    append = False
                    existing = 0
                    partial.unlink(missing_ok=True)
                mode = "ab" if append else "wb"
                with partial.open(mode) as stream:
                    stream.write(response.body)
                actual_size = partial.stat().st_size
                if actual_size > expected_size:
                    raise ModelTransferError("odpowiedź przekroczyła rozmiar modelu")
                if actual_size != expected_size:
                    raise ModelTransferError("pobieranie przerwane przed oczekiwanym rozmiarem")
                if sha256_file(partial) != expected_sha256.lower():
                    raise ModelTransferError("SHA-256 modelu niezgodny")
                os.replace(partial, final)
                return final
            except (OSError, ModelTransferError) as error:
                last_error = error
                if attempt >= self.retries:
                    raise
                time.sleep(0)
        raise ModelTransferError(str(last_error))


def validate_gguf_header(path: Path, expected_sha256: str | None = None, expected_size: int | None = None) -> dict[str, object]:
    if path.is_symlink() or not path.is_file():
        raise ModelTransferError("GGUF nie jest zwykłym plikiem")
    size = path.stat().st_size
    if expected_size is not None and size != expected_size:
        raise ModelTransferError("rozmiar GGUF niezgodny")
    with path.open("rb") as stream:
        header = stream.read(24)
    if len(header) < 8 or header[:4] != GGUF_MAGIC:
        raise ModelTransferError("nieobsługiwany lub uszkodzony nagłówek GGUF")
    version = int.from_bytes(header[4:8], "little")
    if version not in (1, 2, 3):
        raise ModelTransferError("nieobsługiwana wersja GGUF")
    digest = sha256_file(path)
    if expected_sha256 and digest != expected_sha256.lower():
        raise ModelTransferError("SHA-256 GGUF niezgodny")
    return {"magic": "GGUF", "version": version, "size_bytes": size, "sha256": digest}


def import_saf_file(source: Path, store: QuotaStore, relative: str, expected_sha256: str | None = None) -> Path:
    if source.is_symlink() or not source.is_file():
        raise ModelTransferError("źródło SAF nie jest zwykłym plikiem")
    validate_gguf_header(source, expected_sha256)
    destination = store._safe(relative)
    if destination.suffix.lower() != ".gguf":
        raise ModelTransferError("import wymaga pliku .gguf")
    store.ensure_capacity(source.stat().st_size)
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_name(destination.name + ".import.part")
    with source.open("rb") as src, temporary.open("xb") as dst:
        shutil.copyfileobj(src, dst, length=1024 * 1024)
    if expected_sha256 and sha256_file(temporary) != expected_sha256.lower():
        temporary.unlink(missing_ok=True)
        raise ModelTransferError("SHA-256 zmienił się podczas importu")
    os.replace(temporary, destination)
    return destination
