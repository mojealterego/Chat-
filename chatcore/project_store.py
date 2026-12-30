"""Trwaly magazyn projektow Game/App Buildera (odpowiednik Androida).

Projekty JSON IR w plikach <root>/<kind>/<id>.json, zapis atomowy
(tmp + rename), lista z metadanymi i SHA-256, wczytywanie fail-closed,
usuwanie tylko z jawnym potwierdzeniem. Sekrety nigdy w projektach.
Android: ProjectStore.kt (filesDir/projects, ta sama semantyka).
"""
import hashlib
import json
import re
import unicodedata
from dataclasses import dataclass
from pathlib import Path

KINDS = ("game", "app")
MAX_PROJECTS = 100
MAX_BYTES = 2_000_000
_ID = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
_SECRET_KEYS = {"password", "token", "secret", "api_key", "apikey"}


def slugify(title: str) -> str:
    title = title.replace("ł", "l").replace("Ł", "L")
    text = unicodedata.normalize("NFKD", title)
    text = "".join(c for c in text if not unicodedata.combining(c))
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:64]
    return slug or "projekt"


@dataclass(frozen=True)
class ProjectMeta:
    kind: str
    id: str
    title: str
    archetype: str
    sha256: str
    size: int


def _check_no_secrets(node) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            if str(key).lower() in _SECRET_KEYS:
                raise ValueError(f"sekret w projekcie: {key}")
            _check_no_secrets(value)
    elif isinstance(node, list):
        for value in node:
            _check_no_secrets(value)


def validate_ir(raw: str) -> dict:
    if len(raw.encode("utf-8")) > MAX_BYTES:
        raise ValueError("projekt za duzy")
    doc = json.loads(raw)
    if not isinstance(doc, dict) or doc.get("ir_version") != "1.0":
        raise ValueError("brak ir_version 1.0")
    project = doc.get("project")
    if not isinstance(project, dict) or not project.get("title"):
        raise ValueError("brak project.title")
    _check_no_secrets(doc)
    return doc


class ProjectStore:
    def __init__(self, root):
        self.root = Path(root)

    def _dir(self, kind: str) -> Path:
        if kind not in KINDS:
            raise ValueError(f"nieznany rodzaj: {kind}")
        return self.root / kind

    def _path(self, kind: str, project_id: str) -> Path:
        if not _ID.match(project_id):
            raise ValueError(f"zle id projektu: {project_id}")
        return self._dir(kind) / f"{project_id}.json"

    def save(self, kind: str, raw: str) -> ProjectMeta:
        doc = validate_ir(raw)
        project_id = slugify(str(doc["project"]["title"]))
        path = self._path(kind, project_id)
        existing = self.list(kind)
        if not path.exists() and len(existing) >= MAX_PROJECTS:
            raise ValueError("limit projektow")
        path.parent.mkdir(parents=True, exist_ok=True)
        tmp = path.with_suffix(".tmp")
        tmp.write_text(raw, encoding="utf-8")
        tmp.replace(path)
        return self._meta(kind, path, doc, raw)

    def _meta(self, kind, path, doc, raw) -> ProjectMeta:
        data = raw.encode("utf-8")
        return ProjectMeta(
            kind=kind, id=path.stem,
            title=str(doc["project"]["title"]),
            archetype=str(doc["project"].get("archetype", "")),
            sha256=hashlib.sha256(data).hexdigest(), size=len(data))

    def list(self, kind: str) -> list[ProjectMeta]:
        folder = self._dir(kind)
        if not folder.exists():
            return []
        metas = []
        for path in sorted(folder.glob("*.json")):
            try:
                raw = path.read_text(encoding="utf-8")
                metas.append(self._meta(kind, path, validate_ir(raw), raw))
            except (ValueError, OSError):
                continue  # uszkodzony plik pomijany, nie awaria listy
        return metas

    def load(self, kind: str, project_id: str) -> str:
        raw = self._path(kind, project_id).read_text(encoding="utf-8")
        validate_ir(raw)
        return raw

    def delete(self, kind: str, project_id: str,
               confirmed: bool = False) -> None:
        if not confirmed:
            raise ValueError("usuwanie wymaga potwierdzenia")
        self._path(kind, project_id).unlink()
