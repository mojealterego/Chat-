#!/usr/bin/env python3
"""Katalog modeli GGUF rdzenia czatu Chat+ (fala 1 integracji).

Kod własny. Wagi nie są w repo i nie są pobierane automatycznie:
wpis katalogu to kontrakt — licencja, warunki użycia i miejsce na
SHA-256 konkretnego pliku GGUF, uzupełniane przy intake wag z
Hugging Face. Model bez zweryfikowanego SHA-256 nie może zostać
oznaczony jako gotowy (fail-closed w manager.py).

Licencje wg intake paczek z 30.12.2026 (docs/COMPONENTS.md,
intake/*/TRESC.md):
- DeepSeek-R1: kod/dokumentacja MIT; destylaty 1.5B-14B do katalogu
  rozumowania po sprawdzeniu karty modelu i warunków modelu bazowego
  dla każdego wariantu osobno.
- Gemma: kod Apache-2.0, wagi pod Gemma Terms of Use + polityka
  zastosowań zabronionych — katalog warunkowy.
- Granite 4.0: Apache-2.0 kod i wagi (IBM) — najczystsza licencja.
- Falcon-H1: brak pliku LICENSE w paczce — warunkowo, dopiero po
  weryfikacji licencji wag na Hugging Face.
"""
import re

_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")


# Statusy intake wag (docs/INTAKE-WAG.md): do pobrania wchodzi tylko
# model ze statusem "gotowy-do-pobrania" i zweryfikowanym SHA-256.
INTAKE_STATUSES = ("przygotowany", "gotowy-do-pobrania", "pobrany",
                   "zweryfikowany", "zablokowany-licencyjnie")


def _intake(**kw):
    """Pola intake wag. Hashow, URL i rozmiarow nie wymyslamy:
    None = do zweryfikowania przy pobraniu z oficjalnego zrodla."""
    base = {"status": "przygotowany", "source_org": None,
            "source_repo": None, "file_name": None,
            "size_bytes": None, "size_estimate_gb": None,
            "ram_estimate_gb": None, "license_verified": False,
            "procedure": "docs/INTAKE-WAG.md"}
    base.update(kw)
    return base


def _model(**kw):
    base = {"sha256": None, "quant": "Q4_K_M", "conditional": False,
            "verified": False, "source": "Hugging Face (repo do "
            "potwierdzenia przy intake wag)", "intake": _intake()}
    base.update(kw)
    return base


MODELS = [
    _model(id="deepseek-r1-distill-qwen-1.5b",
           name="DeepSeek-R1-Distill-Qwen-1.5B", family="DeepSeek-R1",
           params_b=1.5, role="rozumowanie, lekki",
           license="MIT (kod/dokumentacja); karta wariantu i warunki "
                   "modelu bazowego do sprawdzenia przed włączeniem",
           conditional=True),
    _model(id="deepseek-r1-distill-qwen-7b",
           name="DeepSeek-R1-Distill-Qwen-7B", family="DeepSeek-R1",
           params_b=7.0, role="rozumowanie, główny",
           license="MIT (kod/dokumentacja); karta wariantu i warunki "
                   "modelu bazowego do sprawdzenia przed włączeniem",
           conditional=True),
    _model(id="deepseek-r1-distill-qwen-14b",
           name="DeepSeek-R1-Distill-Qwen-14B", family="DeepSeek-R1",
           params_b=14.0, role="rozumowanie, mocne telefony/backend",
           license="MIT (kod/dokumentacja); karta wariantu i warunki "
                   "modelu bazowego do sprawdzenia przed włączeniem",
           conditional=True),
    _model(id="gemma-3-1b-it", name="Gemma 3 1B IT", family="Gemma",
           params_b=1.0, role="czat lekki, wielojęzyczny",
           license="Gemma Terms of Use + Prohibited Use Policy "
                   "(wagi); kod Apache-2.0",
           conditional=True),
    _model(id="gemma-3-4b-it", name="Gemma 3 4B IT", family="Gemma",
           params_b=4.0, role="czat główny, wielojęzyczny",
           license="Gemma Terms of Use + Prohibited Use Policy "
                   "(wagi); kod Apache-2.0",
           conditional=True),
    _model(id="granite-4.0-micro", name="Granite 4.0 Micro",
           family="Granite", params_b=3.0,
           role="czat + tool-calling, lekki",
           license="Apache-2.0 (kod i wagi, IBM)",
           intake=_intake(source_org="ibm-granite (Hugging Face, "
                          "kolekcja wg intake paczki granite-4.0)",
                          size_estimate_gb=1.9, ram_estimate_gb=3.0,
                          license_verified=True)),
    _model(id="granite-4.0-tiny", name="Granite 4.0 Tiny",
           family="Granite", params_b=7.0,
           role="czat + tool-calling, główny",
           license="Apache-2.0 (kod i wagi, IBM)",
           intake=_intake(source_org="ibm-granite (Hugging Face, "
                          "kolekcja wg intake paczki granite-4.0)",
                          size_estimate_gb=4.4, ram_estimate_gb=6.0,
                          license_verified=True)),
    _model(id="falcon-h1-0.5b", name="Falcon-H1 0.5B",
           family="Falcon-H1", params_b=0.5, role="czat ultra-lekki",
           license="NIEZWERYFIKOWANA — brak LICENSE w paczce; "
                   "weryfikacja licencji wag na HF przed włączeniem",
           conditional=True),
    _model(id="falcon-h1-1.5b", name="Falcon-H1 1.5B",
           family="Falcon-H1", params_b=1.5, role="czat lekki",
           license="NIEZWERYFIKOWANA — brak LICENSE w paczce; "
                   "weryfikacja licencji wag na HF przed włączeniem",
           conditional=True),
    _model(id="falcon-h1-3b", name="Falcon-H1 3B",
           family="Falcon-H1", params_b=3.0, role="czat główny",
           license="NIEZWERYFIKOWANA — brak LICENSE w paczce; "
                   "weryfikacja licencji wag na HF przed włączeniem",
           conditional=True),
]


def get_model(model_id):
    for m in MODELS:
        if m["id"] == model_id:
            return m
    raise ValueError(f"nieznany model {model_id!r}")


def validate_catalog(models=MODELS):
    """Zwraca listę błędów katalogu (pusta = OK)."""
    errors = []
    ids = [m["id"] for m in models]
    if len(ids) != len(set(ids)):
        errors.append("zduplikowane id modeli")
    for m in models:
        if not m.get("license"):
            errors.append(f"{m['id']}: brak licencji")
        if m.get("sha256") is not None and not _SHA256_RE.match(
                m["sha256"]):
            errors.append(f"{m['id']}: SHA-256 w złym formacie")
        if m.get("verified") and not m.get("sha256"):
            errors.append(f"{m['id']}: verified bez SHA-256")
        if m.get("conditional") and m.get("verified"):
            errors.append(f"{m['id']}: warunkowy nie może być verified "
                          "przed zdjęciem warunku licencyjnego")
        errors.extend(_validate_intake(m))
    return errors


def _validate_intake(m):
    errors = []
    intake = m.get("intake")
    if not isinstance(intake, dict):
        return [f"{m['id']}: brak pol intake"]
    if intake.get("status") not in INTAKE_STATUSES:
        errors.append(f"{m['id']}: nieznany status intake "
                      f"{intake.get('status')!r}")
    for field in ("size_bytes", "size_estimate_gb", "ram_estimate_gb"):
        value = intake.get(field)
        if value is not None and not (isinstance(value, (int, float))
                                      and value > 0):
            errors.append(f"{m['id']}: intake.{field} musi byc > 0 "
                          "albo None (do weryfikacji przy pobraniu)")
    if intake.get("status") in ("gotowy-do-pobrania", "pobrany",
                                "zweryfikowany"):
        for field in ("source_repo", "file_name", "size_bytes"):
            if not intake.get(field):
                errors.append(f"{m['id']}: status "
                              f"{intake['status']} wymaga intake.{field}")
        if not m.get("sha256"):
            errors.append(f"{m['id']}: status {intake['status']} "
                          "wymaga SHA-256 w katalogu")
        if not intake.get("license_verified"):
            errors.append(f"{m['id']}: status {intake['status']} "
                          "wymaga zweryfikowanej licencji")
    if m.get("verified") and intake.get("status") != "zweryfikowany":
        errors.append(f"{m['id']}: verified wymaga statusu intake "
                      "'zweryfikowany'")
    if m.get("conditional") and intake.get("status") not in (
            "przygotowany", "zablokowany-licencyjnie"):
        errors.append(f"{m['id']}: model warunkowy nie moze przejsc "
                      "intake przed zdjeciem warunku licencyjnego")
    return errors


def ready_models(models=MODELS):
    """Modele dopuszczone do pobrania: niezweryfikowane warunkowe odpadają."""
    return [m for m in models if not m["conditional"]]


def intake_candidates(models=MODELS):
    """Modele przygotowane do intake wag: bezwarunkowe, licencja
    zweryfikowana, procedura opisana (docs/INTAKE-WAG.md)."""
    return [m for m in models if not m["conditional"]
            and m["intake"]["license_verified"]
            and m["intake"]["status"] == "przygotowany"]
