"""Bezpieczenstwo i dane uzytkownika Chat+ (kod wlasny, stdlib).

Zasady:
- Sekrety zyja wylacznie w sejfie (na Androidzie: Android Keystore);
  nigdy w repo, eksportach ani logach. Eksport danych odrzuca klucze
  wygladajace na sekrety (fail-closed).
- Eksport/import danych: JSON z SHA-256 tresci; import weryfikuje hash
  i schemat, zanim cokolwiek nadpisze.
- Usuwanie danych wymaga jawnego potwierdzenia i jest audytowane.
- Dziennik audytu lokalny: append-only, lancuch hashy (kazdy wpis
  zawiera hash poprzedniego), szczegoly sanityzowane z sekretow.
- Kopia zapasowa projektow Game/App Buildera: manifest z SHA-256
  kazdego projektu i calej paczki; odtwarzanie fail-closed.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from typing import Any, Callable, Dict, List, Optional, Protocol

EXPORT_FORMAT = "chatplus-user-data"
EXPORT_VERSION = 1
BACKUP_FORMAT = "chatplus-projects-backup"
BACKUP_VERSION = 1
DELETE_CONFIRM = "USUN"

SECRET_KEY_RE = re.compile(
    r"(secret|password|passwd|token|api[_-]?key|private[_-]?key|credential|session)",
    re.IGNORECASE,
)
CATEGORIES = ("profile", "chats", "projects_game", "projects_app",
              "settings", "memory")


def _canonical(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"))


def sha256_of(obj: Any) -> str:
    return hashlib.sha256(_canonical(obj).encode("utf-8")).hexdigest()


def find_secret_keys(obj: Any, path: str = "") -> List[str]:
    """Sciezki kluczy wygladajacych na sekrety (wartosci nie sa zwracane)."""
    found: List[str] = []
    if isinstance(obj, dict):
        for key, value in obj.items():
            here = f"{path}.{key}" if path else str(key)
            if SECRET_KEY_RE.search(str(key)):
                found.append(here)
            found.extend(find_secret_keys(value, here))
    elif isinstance(obj, list):
        for i, value in enumerate(obj):
            found.extend(find_secret_keys(value, f"{path}[{i}]"))
    return found


def sanitize(obj: Any) -> Any:
    """Kopia struktury z wartosciami sekretow zastapionymi '[redacted]'."""
    if isinstance(obj, dict):
        return {
            k: ("[redacted]" if SECRET_KEY_RE.search(str(k)) else sanitize(v))
            for k, v in obj.items()
        }
    if isinstance(obj, list):
        return [sanitize(v) for v in obj]
    return obj


def redact_text(text: str, secret_values: List[str]) -> str:
    for value in secret_values:
        if value:
            text = text.replace(value, "[redacted]")
    return text


class SecretVault(Protocol):
    """Kontrakt sejfu sekretow.

    Implementacja Android: Android Keystore (klucz AES-GCM w Keystore,
    szyfrogram w SharedPreferences/DataStore; wartosc nigdy nie trafia
    do repo, eksportu ani logu). Tu tylko kontrakt + mock testowy.
    """

    def put(self, name: str, value: str) -> None: ...
    def get(self, name: str) -> Optional[str]: ...
    def delete(self, name: str) -> bool: ...
    def names(self) -> List[str]: ...  # tylko nazwy, nigdy wartosci


class InMemoryVault:
    """Mock sejfu do testow/demo. Nie persystuje; repr bez wartosci."""

    def __init__(self) -> None:
        self._secrets: Dict[str, str] = {}

    def put(self, name: str, value: str) -> None:
        if not name or not isinstance(value, str) or not value:
            raise ValueError("sejf: wymagana nazwa i niepusta wartosc")
        self._secrets[name] = value

    def get(self, name: str) -> Optional[str]:
        return self._secrets.get(name)

    def delete(self, name: str) -> bool:
        return self._secrets.pop(name, None) is not None

    def names(self) -> List[str]:
        return sorted(self._secrets)

    def __repr__(self) -> str:
        return f"InMemoryVault(names={self.names()!r})"


class AuditLog:
    """Lokalny dziennik audytu append-only z lancuchem hashy."""

    def __init__(self, clock: Callable[[], float] = time.time) -> None:
        self._clock = clock
        self.entries: List[Dict[str, Any]] = []

    def append(self, action: str, details: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        prev = self.entries[-1]["hash"] if self.entries else "0" * 64
        entry: Dict[str, Any] = {
            "seq": len(self.entries) + 1,
            "ts": self._clock(),
            "action": action,
            "details": sanitize(details or {}),
            "prev_hash": prev,
        }
        entry["hash"] = sha256_of(entry)
        self.entries.append(entry)
        return entry

    def verify(self) -> bool:
        prev = "0" * 64
        for i, entry in enumerate(self.entries, 1):
            if entry.get("seq") != i or entry.get("prev_hash") != prev:
                return False
            body = {k: v for k, v in entry.items() if k != "hash"}
            if sha256_of(body) != entry.get("hash"):
                return False
            prev = entry["hash"]
        return True


class UserDataStore:
    """Dane uzytkownika w kategoriach + eksport/import/usuwanie."""

    def __init__(self, audit: Optional[AuditLog] = None,
                 clock: Callable[[], float] = time.time) -> None:
        self._clock = clock
        self.audit = audit or AuditLog(clock)
        self.data: Dict[str, Any] = {c: None for c in CATEGORIES}

    def set(self, category: str, value: Any) -> None:
        if category not in CATEGORIES:
            raise ValueError(f"nieznana kategoria: {category}")
        bad = find_secret_keys(value)
        if bad:
            raise ValueError(f"sekrety nie naleza do danych, tylko do sejfu: {bad}")
        self.data[category] = value

    def export_data(self) -> Dict[str, Any]:
        payload = {
            "format": EXPORT_FORMAT,
            "version": EXPORT_VERSION,
            "exported_at": self._clock(),
            "data": self.data,
        }
        payload["sha256"] = sha256_of(payload["data"])
        self.audit.append("export", {"categories": sorted(self.data)})
        return payload

    def import_data(self, payload: Dict[str, Any]) -> None:
        if payload.get("format") != EXPORT_FORMAT:
            raise ValueError("import: zly format")
        if payload.get("version") != EXPORT_VERSION:
            raise ValueError("import: nieobslugiwana wersja")
        data = payload.get("data")
        if not isinstance(data, dict) or set(data) - set(CATEGORIES):
            raise ValueError("import: nieznane kategorie")
        if sha256_of(data) != payload.get("sha256"):
            raise ValueError("import: hash niezgodny, odrzucono (fail-closed)")
        bad = find_secret_keys(data)
        if bad:
            raise ValueError(f"import: sekrety w pliku: {bad}")
        for category in CATEGORIES:
            self.data[category] = data.get(category)
        self.audit.append("import", {"categories": sorted(data)})

    def delete_data(self, categories: Optional[List[str]] = None,
                    confirm: str = "") -> Dict[str, bool]:
        if confirm != DELETE_CONFIRM:
            raise ValueError(f"usuwanie wymaga potwierdzenia {DELETE_CONFIRM!r}")
        targets = categories or list(CATEGORIES)
        unknown = set(targets) - set(CATEGORIES)
        if unknown:
            raise ValueError(f"nieznane kategorie: {sorted(unknown)}")
        removed = {}
        for category in targets:
            removed[category] = self.data[category] is not None
            self.data[category] = None
        self.audit.append("delete", {"categories": sorted(targets)})
        return removed


def backup_projects(game_projects: List[Dict[str, Any]],
                    app_projects: List[Dict[str, Any]],
                    clock: Callable[[], float] = time.time) -> Dict[str, Any]:
    """Paczka kopii zapasowej projektow z manifestem SHA-256."""
    for label, projects in (("game", game_projects), ("app", app_projects)):
        for project in projects:
            bad = find_secret_keys(project)
            if bad:
                raise ValueError(f"backup {label}: sekrety w projekcie: {bad}")
    manifest = {
        "game": [{"id": p.get("id"), "sha256": sha256_of(p)}
                 for p in game_projects],
        "app": [{"id": p.get("id"), "sha256": sha256_of(p)}
                for p in app_projects],
    }
    bundle: Dict[str, Any] = {
        "format": BACKUP_FORMAT,
        "version": BACKUP_VERSION,
        "created_at": clock(),
        "manifest": manifest,
        "projects": {"game": game_projects, "app": app_projects},
    }
    bundle["sha256"] = sha256_of(bundle["projects"])
    return bundle


def verify_backup(bundle: Dict[str, Any]) -> bool:
    if bundle.get("format") != BACKUP_FORMAT:
        return False
    if bundle.get("version") != BACKUP_VERSION:
        return False
    projects = bundle.get("projects") or {}
    if sha256_of(projects) != bundle.get("sha256"):
        return False
    manifest = bundle.get("manifest") or {}
    for kind in ("game", "app"):
        entries = manifest.get(kind) or []
        items = projects.get(kind) or []
        if len(entries) != len(items):
            return False
        for entry, project in zip(entries, items):
            if entry.get("id") != project.get("id"):
                return False
            if entry.get("sha256") != sha256_of(project):
                return False
    return True


def restore_backup(bundle: Dict[str, Any],
                   audit: Optional[AuditLog] = None) -> Dict[str, Any]:
    if not verify_backup(bundle):
        raise ValueError("backup: weryfikacja nieudana, odrzucono (fail-closed)")
    if audit is not None:
        audit.append("backup_restore", {
            "game": len(bundle["projects"]["game"]),
            "app": len(bundle["projects"]["app"]),
        })
    return bundle["projects"]
