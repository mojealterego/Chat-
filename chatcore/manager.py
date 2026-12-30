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

try:
    from .catalog import get_model
except ImportError:  # uruchomienie jako skrypt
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
        try:
            from .catalog import MODELS
        except ImportError:
            from catalog import MODELS
        return [self.status(m["id"]) for m in MODELS]

    def save_registry(self, path):
        Path(path).write_text(json.dumps(self.registry(),
                                          ensure_ascii=False, indent=2),
                               encoding="utf-8")


# --- Menedzer modeli w Androidzie: odpowiednik logiki ModelManager.kt ---
# Stany pobrania i blokady fail-closed, wspolne dla Pythona i Kotlina.
DOWNLOAD_STATES = ("absent", "partial", "downloading", "verifying",
                   "ready", "unverified", "blocked")


def download_blocker(model):
    """Powod blokady pobrania albo None. Fail-closed: model warunkowy,
    niezweryfikowana licencja albo brak SHA-256/rozmiaru/pliku z intake
    blokuja pobieranie — wag nie pobieramy na slepo."""
    if model.get("conditional"):
        return "warunkowy: najpierw weryfikacja licencji wag"
    intake = model.get("intake") or {}
    if not intake.get("license_verified"):
        return "licencja wag niezweryfikowana"
    if intake.get("status") != "gotowy-do-pobrania":
        return f"intake: status {intake.get('status')!r}, " \
               "wymagany 'gotowy-do-pobrania'"
    for field in ("source_repo", "file_name", "size_bytes"):
        if not intake.get(field):
            return f"intake: brak {field}"
    if not model.get("sha256"):
        return "brak SHA-256 w katalogu"
    return None


class DownloadSession:
    """Pobieranie wznawialne do .part: doklejanie chunkow tylko na
    wlasciwym offsecie, postep, anulowanie zachowuje .part,
    finalizacja przez ModelManager.finalize (SHA-256 fail-closed)."""

    def __init__(self, manager, model_id):
        self.manager = manager
        self.model_id = model_id
        self.model = get_model(model_id)
        blocker = download_blocker(self.model)
        if blocker:
            raise ModelError(f"{model_id}: pobieranie zablokowane — "
                             f"{blocker}")
        self.total = self.model["intake"]["size_bytes"]
        self.cancelled = False

    @property
    def offset(self):
        _, part = self.manager._paths(self.model_id)
        return part.stat().st_size if part.exists() else 0

    def plan(self, url, token=None):
        """Naglowki wznowienia; token tylko do naglowka Authorization,
        nigdy do logow ani na dysk."""
        headers = {}
        if self.offset:
            headers["Range"] = f"bytes={self.offset}-"
        if token:
            headers["Authorization"] = f"Bearer {token}"
        return {"url": url, "resume_from": self.offset,
                "headers": headers, "total_bytes": self.total}

    def append(self, chunk, at_offset):
        if self.cancelled:
            raise ModelError("sesja anulowana — .part zachowany, "
                             "wznowienie od offsetu")
        if at_offset != self.offset:
            raise ModelError(f"chunk na offsecie {at_offset}, "
                             f"oczekiwany {self.offset}")
        if self.offset + len(chunk) > self.total:
            raise ModelError("chunk przekracza rozmiar z intake")
        _, part = self.manager._paths(self.model_id)
        with open(part, "ab") as fh:
            fh.write(chunk)
        return self.progress()

    def progress(self):
        done = self.offset
        return {"downloaded": done, "total": self.total,
                "fraction": done / self.total if self.total else 0.0,
                "complete": done == self.total}

    def cancel(self):
        self.cancelled = True
        return self.progress()

    def discard_partial(self):
        _, part = self.manager._paths(self.model_id)
        if part.exists():
            part.unlink()
        return self.manager.status(self.model_id)

    def finish(self):
        if not self.progress()["complete"]:
            raise ModelError("pobieranie niekompletne — brak finalizacji")
        return self.manager.finalize(self.model_id)


class InMemoryTokenStore(TokenStore):
    """Tylko testy/demo: token w pamieci procesu, nigdy na dysk.
    Na Androidzie obowiazuje KeystoreTokenStore (ModelManager.kt)."""

    def __init__(self):
        self._token = None

    def get_token(self):
        return self._token

    def set_token(self, token):
        self._token = token or None

    def clear(self):
        self._token = None

    def __repr__(self):
        return "InMemoryTokenStore(token=***)"
