#!/usr/bin/env python3
"""Menedżer modeli GGUF (fala 1) — kod własny, czysty stdlib.

Kontrakt pobierania wznawialnego (jak w Chat+ model managerze):
plik ląduje jako `<id>.gguf.part`, wznowienie dokleja od rozmiaru
częściowego (nagłówek Range), po ukończeniu weryfikacja SHA-256
i dopiero wtedy atomowe przemianowanie na `<id>.gguf`. Model bez
SHA-256 w katalogu nigdy nie przechodzi do stanu `ready`
(fail-closed) — hash uzupełnia intake wag.

Token Hugging Face: kontrakt TokenStore; na Androidzie implementacja
trzyma token w Android Keystore (AES/GCM, klucz nieopuszczający
Keystore), nigdy w pliku ani w repo. Tu tylko interfejs i odmowa
zapisywania tokenu wprost.
"""
import hashlib
import json
from pathlib import Path

from catalog import get_model


class ModelError(Exception):
    pass


class TokenStore:
    """Kontrakt bezpiecznego magazynu tokenu HF (Android Keystore)."""

    def get_token(self):
        raise NotImplementedError(
            "implementacja Android: Android Keystore, alias "
            "chatplus_hf_token; token nigdy w pliku/repo")

    def set_token(self, token):
        raise NotImplementedError(
            "implementacja Android: szyfrowanie kluczem z Keystore")


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


class ModelManager:
    def __init__(self, models_dir):
        self.dir = Path(models_dir)
        self.dir.mkdir(parents=True, exist_ok=True)

    def _paths(self, model_id):
        return (self.dir / f"{model_id}.gguf",
                self.dir / f"{model_id}.gguf.part")

    def status(self, model_id):
        model = get_model(model_id)
        final, part = self._paths(model_id)
        if final.exists():
            state = "ready" if model["sha256"] else "unverified"
        elif part.exists():
            state = "partial"
        else:
            state = "absent"
        return {"id": model_id, "state": state,
                "conditional": model["conditional"],
                "sha256_known": bool(model["sha256"]),
                "partial_bytes": part.stat().st_size
                if part.exists() else 0}

    def download_plan(self, model_id, url):
        """Plan pobrania/wznowienia: nagłówki Range od rozmiaru .part."""
        model = get_model(model_id)
        if model["conditional"]:
            raise ModelError(
                f"{model_id}: model warunkowy — najpierw weryfikacja "
                "licencji wag, pobieranie zablokowane")
        _, part = self._paths(model_id)
        offset = part.stat().st_size if part.exists() else 0
        headers = {"Range": f"bytes={offset}-"} if offset else {}
        return {"url": url, "resume_from": offset, "headers": headers,
                "part_path": str(part)}

    def finalize(self, model_id):
        """Weryfikuje .part i promuje do .gguf. Fail-closed bez hasha."""
        model = get_model(model_id)
        final, part = self._paths(model_id)
        if not part.exists():
            raise ModelError(f"{model_id}: brak pliku częściowego")
        if not model["sha256"]:
            raise ModelError(
                f"{model_id}: brak SHA-256 w katalogu — intake wag "
                "musi uzupełnić hash przed oznaczeniem jako gotowy")
        digest = sha256_file(part)
        if digest != model["sha256"]:
            raise ModelError(
                f"{model_id}: SHA-256 niezgodny (plik odrzucony, "
                ".part zachowany do diagnostyki)")
        part.replace(final)
        return self.status(model_id)

    def registry(self):
        from catalog import MODELS
        return [self.status(m["id"]) for m in MODELS]

    def save_registry(self, path):
        Path(path).write_text(json.dumps(self.registry(),
                                          ensure_ascii=False, indent=2),
                               encoding="utf-8")
