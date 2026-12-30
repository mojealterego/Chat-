"""Moduł foto Chat+ — kod własny (fala 3 integracji).

Kontrakt edycji zdjęć bez kopiowania cudzego kodu: narzędzia GPL
(GIMP/darktable) działają wyłącznie jako zewnętrzne aplikacje za
zaporą IPC/MCP; tutaj żyje tylko opis operacji, metadane EXIF
i kolejka wsadowa, które taki adapter może wykonać.
"""
from __future__ import annotations

import hashlib
import struct
from dataclasses import dataclass, field

OPS = {"crop", "resize", "rotate", "exposure", "white_balance",
       "denoise", "sharpen", "export"}


@dataclass
class EditOp:
    name: str
    params: dict = field(default_factory=dict)

    def validate(self) -> list[str]:
        errors = []
        if self.name not in OPS:
            errors.append(f"nieznana operacja: {self.name}")
        if self.name == "crop":
            for k in ("x", "y", "w", "h"):
                if not isinstance(self.params.get(k), (int, float)):
                    errors.append(f"crop wymaga liczbowego {k}")
            if self.params.get("w", 1) <= 0 or self.params.get("h", 1) <= 0:
                errors.append("crop: w/h muszą być > 0")
        if self.name == "rotate" and self.params.get("degrees") not in (90, 180, 270):
            errors.append("rotate: dozwolone 90/180/270")
        if self.name == "export" and self.params.get("format") not in ("jpeg", "png", "webp", "tiff"):
            errors.append("export: format jpeg/png/webp/tiff")
        return errors


@dataclass
class EditRecipe:
    source: str
    ops: list[EditOp] = field(default_factory=list)
    destructive: bool = False  # oryginał nigdy nie jest nadpisywany

    def validate(self) -> list[str]:
        errors = []
        if self.destructive:
            errors.append("edycja destrukcyjna zabroniona: oryginał zostaje")
        for op in self.ops:
            errors += op.validate()
        return errors


# --- EXIF: minimalny parser JPEG APP1 / TIFF (tylko odczyt) ---

_TAGS = {0x010F: "make", 0x0110: "model", 0x0112: "orientation",
         0x0132: "datetime", 0x0100: "width", 0x0101: "height",
         0x013B: "artist", 0x8298: "copyright"}


def parse_exif_jpeg(data: bytes) -> dict:
    """Zwraca słownik pól EXIF z JPEG; pusty, gdy brak APP1/Exif."""
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        return {}
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            break
        marker = data[pos + 1]
        size = struct.unpack(">H", data[pos + 2:pos + 4])[0]
        seg = data[pos + 4:pos + 2 + size]
        if marker == 0xE1 and seg[:6] == b"Exif\x00\x00":
            return _parse_tiff(seg[6:])
        if marker == 0xDA:  # start of scan
            break
        pos += 2 + size
    return {}


def _parse_tiff(tiff: bytes) -> dict:
    if len(tiff) < 8:
        return {}
    endian = "<" if tiff[:2] == b"II" else ">" if tiff[:2] == b"MM" else None
    if endian is None:
        return {}
    ifd_off = struct.unpack(endian + "I", tiff[4:8])[0]
    if ifd_off + 2 > len(tiff):
        return {}
    count = struct.unpack(endian + "H", tiff[ifd_off:ifd_off + 2])[0]
    out = {}
    for i in range(count):
        entry = tiff[ifd_off + 2 + i * 12: ifd_off + 14 + i * 12]
        if len(entry) < 12:
            break
        tag, typ, num = struct.unpack(endian + "HHI", entry[:8])
        name = _TAGS.get(tag)
        if not name:
            continue
        raw = entry[8:12]
        if typ == 2:  # ASCII
            if num > 4:
                off = struct.unpack(endian + "I", raw)[0]
                raw = tiff[off:off + num]
            out[name] = raw.split(b"\x00")[0].decode("utf-8", "replace")
        elif typ == 3 and num >= 1:  # SHORT
            out[name] = struct.unpack(endian + "H", raw[:2])[0]
        elif typ == 4 and num >= 1:  # LONG
            out[name] = struct.unpack(endian + "I", raw)[0]
    return out


def strip_gps(exif: dict) -> dict:
    """Kopia bez pól lokalizacji — prywatność przy eksporcie."""
    return {k: v for k, v in exif.items() if not k.lower().startswith("gps")}


# --- Kolejka wsadowa ---

@dataclass
class BatchJob:
    recipe: EditRecipe
    status: str = "queued"  # queued|done|failed
    error: str = ""
    attempts: int = 0

    @property
    def key(self) -> str:
        raw = self.recipe.source + "|" + ",".join(
            f"{o.name}:{sorted(o.params.items())}" for o in self.recipe.ops)
        return hashlib.sha256(raw.encode()).hexdigest()


class PhotoBatchQueue:
    """Kolejka wsadowa z deduplikacją i ponowieniem; handler = adapter
    zewnętrznego narzędzia (IPC/MCP) albo własny silnik."""

    def __init__(self, max_attempts: int = 2):
        self.jobs: list[BatchJob] = []
        self.max_attempts = max_attempts

    def add(self, recipe: EditRecipe) -> BatchJob:
        errors = recipe.validate()
        if errors:
            raise ValueError("; ".join(errors))
        job = BatchJob(recipe)
        for existing in self.jobs:
            if existing.key == job.key:
                return existing
        self.jobs.append(job)
        return job

    def run(self, handler) -> dict:
        done = failed = 0
        for job in self.jobs:
            if job.status == "done":
                continue
            while job.attempts < self.max_attempts:
                job.attempts += 1
                try:
                    handler(job.recipe)
                    job.status, job.error = "done", ""
                    break
                except Exception as exc:  # adapter może paść — ponawiamy
                    job.error = str(exc)
            if job.status == "done":
                done += 1
            else:
                job.status = "failed"
                failed += 1
        return {"done": done, "failed": failed, "total": len(self.jobs)}
