"""Notatki lokalne z tagami i wyszukiwaniem (offline-first).

Model odpowiednika ekranu Notatki w Androidzie: tytul, tresc,
tagi znormalizowane, przypinanie, wyszukiwanie bez znakow
diakrytycznych (prefiks AND) i filtr tagu. Nic nie wychodzi
poza urzadzenie, sekrety odrzucane fail-closed.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
import uuid
from collections import Counter
from dataclasses import asdict, dataclass, field
from datetime import datetime

MAX_NOTES = 2000
MAX_TITLE = 200
MAX_BODY = 20000
MAX_TAGS = 20
MAX_TAG = 40
_SECRET = re.compile(r"(api[_-]?key|haslo|password|token|secret)\s*[:=]",
                     re.IGNORECASE)
_TAG_CLEAN = re.compile(r"[^a-z0-9_-]+")


def fold(text: str) -> str:
    """Male litery bez znakow diakrytycznych (PL: l z kreska osobno)."""
    text = (text or "").replace("ł", "l").replace("Ł", "L")
    decomposed = unicodedata.normalize("NFKD", text)
    plain = "".join(c for c in decomposed
                    if not unicodedata.combining(c))
    return plain.lower()


def normalize_tags(tags) -> list[str]:
    """Tagi: bez #, male litery, bez diakrytykow, unikalne, limit."""
    if tags is None:
        return []
    if isinstance(tags, str):
        tags = re.split(r"[\s,;]+", tags)
    out: list[str] = []
    for raw in tags:
        tag = _TAG_CLEAN.sub("-", fold(str(raw).strip().lstrip("#")))
        tag = tag.strip("-_")[:MAX_TAG].strip("-_")
        if tag and tag not in out:
            out.append(tag)
    if len(out) > MAX_TAGS:
        raise ValueError("za duzo tagow")
    return out


@dataclass
class Note:
    title: str
    body: str = ""
    tags: list = field(default_factory=list)
    pinned: bool = False
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    created: str = field(
        default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    updated: str = field(
        default_factory=lambda: datetime.now().isoformat(timespec="seconds"))


def _validate(title: str, body: str) -> tuple[str, str]:
    title = (title or "").strip()
    body = body or ""
    if not title or len(title) > MAX_TITLE:
        raise ValueError("tytul pusty albo za dlugi")
    if len(body) > MAX_BODY:
        raise ValueError("tresc za dluga")
    if _SECRET.search(title) or _SECRET.search(body):
        raise ValueError("sekret w notatce")
    return title, body


class NoteBook:
    def __init__(self, notes=None):
        self._notes = list(notes or [])

    def add(self, title, body="", tags=None, pinned=False):
        title, body = _validate(title, body)
        if len(self._notes) >= MAX_NOTES:
            raise ValueError("limit notatek")
        note = Note(title=title, body=body,
                    tags=normalize_tags(tags), pinned=bool(pinned))
        self._notes.append(note)
        return note

    def _get(self, note_id):
        for note in self._notes:
            if note.id == note_id:
                return note
        raise KeyError(note_id)

    def edit(self, note_id, title=None, body=None, tags=None):
        note = self._get(note_id)
        new_title, new_body = _validate(
            note.title if title is None else title,
            note.body if body is None else body)
        note.title, note.body = new_title, new_body
        if tags is not None:
            note.tags = normalize_tags(tags)
        note.updated = datetime.now().isoformat(timespec="seconds")
        return note

    def set_pinned(self, note_id, pinned=True):
        note = self._get(note_id)
        note.pinned = bool(pinned)
        return note

    def delete(self, note_id, confirm=None):
        if confirm != "USUN":
            raise PermissionError("usuwanie wymaga potwierdzenia USUN")
        before = len(self._notes)
        self._notes = [n for n in self._notes if n.id != note_id]
        return len(self._notes) != before

    def list(self):
        """Przypiete najpierw, potem ostatnio zmieniane."""
        ordered = sorted(self._notes,
                         key=lambda n: (n.pinned, n.updated),
                         reverse=True)
        return [asdict(n) for n in ordered]

    def tags(self):
        """Tagi z liczba notatek, najczestsze najpierw."""
        counts = Counter(tag for note in self._notes
                         for tag in note.tags)
        return [{"tag": tag, "count": count} for tag, count in
                sorted(counts.items(),
                       key=lambda kv: (-kv[1], kv[0]))]

    def search(self, query="", tag=None, limit=50):
        """Prefiks AND po tytule/tresci/tagach, bez diakrytykow;
        opcjonalny filtr jednego tagu; ranking: tytul > tag > tresc."""
        terms = fold(query).split()
        wanted = normalize_tags([tag])[0] if tag else None
        scored = []
        for note in self._notes:
            if wanted and wanted not in note.tags:
                continue
            title_words = fold(note.title).split()
            body_words = fold(note.body).split()
            score = 0
            for term in terms:
                if any(w.startswith(term) for w in title_words):
                    score += 3
                elif any(t.startswith(term) for t in note.tags):
                    score += 2
                elif any(w.startswith(term) for w in body_words):
                    score += 1
                else:
                    break
            else:
                scored.append((note.pinned, score, note.updated, note))
        scored.sort(key=lambda item: item[:3], reverse=True)
        return [asdict(item[3]) for item in scored[:max(0, limit)]]

    def export(self):
        return {"version": 1,
                "notes": [asdict(n) for n in self._notes]}

    @classmethod
    def import_(cls, data):
        if not isinstance(data, dict) or data.get("version") != 1:
            raise ValueError("nieznana wersja eksportu notatek")
        notes = []
        for item in data.get("notes", []):
            note = Note(**{k: item[k] for k in item
                           if k in Note.__dataclass_fields__})
            _validate(note.title, note.body)
            note.tags = normalize_tags(note.tags)
            notes.append(note)
        return cls(notes[:MAX_NOTES])

    def state_hash(self):
        raw = json.dumps(self.export(), sort_keys=True,
                         ensure_ascii=False)
        return hashlib.sha256(raw.encode()).hexdigest()
