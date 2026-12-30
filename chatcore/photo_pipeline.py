#!/usr/bin/env python3
"""Potok foto Chat+ — kod własny (własne zamienniki, cd.).

Rozwinięcie kontraktu z chatcore/photo.py w kompletny potok:
operacje niedestrukcyjne z walidacją zakresów, presety edycji,
plan eksportu bez GPS (sidecar JSON) i kolejka wsadowa na wiele
źródeł. Silniki GPL (GIMP/darktable) nadal wyłącznie jako narzędzia
zewnętrzne za zaporą IPC/MCP — tutaj żyje tylko opis potoku, który
taki adapter albo własny silnik wykonuje; oryginał nigdy nie jest
nadpisywany.
"""
from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field

from chatcore.photo import (EditOp, EditRecipe, PhotoBatchQueue,
                            parse_exif_jpeg, strip_gps)

# Zakresy parametrów operacji (walidacja potoku, fail-closed).
PARAM_RANGES = {
    "exposure": {"ev": (-5.0, 5.0)},
    "white_balance": {"kelvin": (2000, 12000), "tint": (-100, 100)},
    "denoise": {"strength": (0.0, 1.0)},
    "sharpen": {"amount": (0.0, 3.0), "radius": (0.1, 5.0)},
    "resize": {"width": (16, 20000), "height": (16, 20000)},
}

EXPORT_FORMATS = ("jpeg", "png", "webp", "tiff")

# Presety: nazwane zestawy operacji niedestrukcyjnych.
PRESETS: dict[str, list[EditOp]] = {
    "portret": [
        EditOp("white_balance", {"kelvin": 5500, "tint": 5}),
        EditOp("exposure", {"ev": 0.3}),
        EditOp("denoise", {"strength": 0.35}),
        EditOp("sharpen", {"amount": 0.6, "radius": 1.0}),
    ],
    "krajobraz": [
        EditOp("exposure", {"ev": -0.2}),
        EditOp("sharpen", {"amount": 1.2, "radius": 0.8}),
    ],
    "noc": [
        EditOp("exposure", {"ev": 1.0}),
        EditOp("denoise", {"strength": 0.8}),
        EditOp("white_balance", {"kelvin": 3800, "tint": 0}),
    ],
    "czarno-biale": [
        EditOp("exposure", {"ev": 0.15}),
        EditOp("sharpen", {"amount": 0.9, "radius": 1.2}),
    ],
    "miniaturka": [
        EditOp("resize", {"width": 800, "height": 800}),
        EditOp("sharpen", {"amount": 0.5, "radius": 0.6}),
    ],
}


def validate_pipeline_ops(ops: list[EditOp]) -> list[str]:
    """Walidacja operacji potoku: kontrakt photo.py + zakresy."""
    errors: list[str] = []
    for op in ops:
        errors += op.validate()
        for param, (lo, hi) in PARAM_RANGES.get(op.name, {}).items():
            value = op.params.get(param)
            if value is None:
                continue
            if not isinstance(value, (int, float)) or isinstance(value, bool):
                errors.append(f"{op.name}.{param} musi być liczbą")
            elif not lo <= value <= hi:
                errors.append(
                    f"{op.name}.{param}={value} poza zakresem {lo}..{hi}")
    return errors


def apply_preset(source: str, preset: str,
                 extra_ops: list[EditOp] | None = None) -> EditRecipe:
    """Recepta niedestrukcyjna z presetu (+ opcjonalne operacje)."""
    if preset not in PRESETS:
        raise ValueError(
            f"nieznany preset: {preset} (dostępne: {sorted(PRESETS)})")
    ops = [EditOp(o.name, dict(o.params)) for o in PRESETS[preset]]
    ops += list(extra_ops or [])
    recipe = EditRecipe(source=source, ops=ops, destructive=False)
    errors = validate_pipeline_ops(ops) + recipe.validate()
    if errors:
        raise ValueError("; ".join(errors))
    return recipe


@dataclass
class ExportPlan:
    """Plan eksportu: operacje + czysty EXIF + sidecar do zapisu."""
    source: str
    target: str
    format: str
    ops: list[EditOp]
    exif: dict = field(default_factory=dict)
    gps_removed: bool = True

    def sidecar_json(self) -> str:
        payload = {
            "source": self.source,
            "target": self.target,
            "format": self.format,
            "destructive": False,
            "gps_removed": self.gps_removed,
            "ops": [{"name": o.name, "params": o.params} for o in self.ops],
            "exif": self.exif,
            "plan_sha256": self.sha256(),
        }
        return json.dumps(payload, ensure_ascii=False, indent=2,
                          sort_keys=True)

    def sha256(self) -> str:
        raw = json.dumps(
            {"source": self.source, "target": self.target,
             "ops": [(o.name, sorted(o.params.items())) for o in self.ops]},
            ensure_ascii=False, sort_keys=True)
        return hashlib.sha256(raw.encode()).hexdigest()


def export_plan(recipe: EditRecipe, fmt: str = "jpeg",
                exif: dict | None = None,
                jpeg_bytes: bytes | None = None,
                keep_gps: bool = False) -> ExportPlan:
    """Plan eksportu bez GPS (domyślnie); oryginał zostaje nietknięty."""
    if fmt not in EXPORT_FORMATS:
        raise ValueError(f"format eksportu: {EXPORT_FORMATS}")
    errors = validate_pipeline_ops(recipe.ops) + recipe.validate()
    if errors:
        raise ValueError("; ".join(errors))
    if exif is None and jpeg_bytes is not None:
        exif = parse_exif_jpeg(jpeg_bytes)
    clean = dict(exif or {})
    gps_removed = not keep_gps
    if gps_removed:
        clean = strip_gps(clean)
    stem = recipe.source.rsplit(".", 1)[0]
    ext = "jpg" if fmt == "jpeg" else fmt
    ops = list(recipe.ops) + [EditOp("export", {"format": fmt})]
    return ExportPlan(source=recipe.source, target=f"{stem}_export.{ext}",
                      format=fmt, ops=ops, exif=clean,
                      gps_removed=gps_removed)


class PhotoPipeline:
    """Kolejka potoku: wiele źródeł × preset, deduplikacja, raport."""

    def __init__(self, max_attempts: int = 2):
        self.queue = PhotoBatchQueue(max_attempts=max_attempts)
        self.plans: dict[str, ExportPlan] = {}

    def enqueue(self, sources: list[str], preset: str,
                fmt: str = "jpeg") -> list[ExportPlan]:
        plans = []
        for source in sources:
            recipe = apply_preset(source, preset)
            plan = export_plan(recipe, fmt=fmt)
            job = self.queue.add(recipe)
            self.plans[job.key] = plan
            plans.append(plan)
        return plans

    def run(self, handler) -> dict:
        """handler(plan) wykonuje eksport (adapter IPC/MCP/silnik)."""
        def _run(recipe: EditRecipe):
            key = hashlib.sha256(
                (recipe.source + "|" + ",".join(
                    f"{o.name}:{sorted(o.params.items())}"
                    for o in recipe.ops)).encode()).hexdigest()
            handler(self.plans[key])
        result = self.queue.run(_run)
        result["plans"] = len(self.plans)
        return result
