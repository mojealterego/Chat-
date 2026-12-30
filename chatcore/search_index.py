"""Wyszukiwanie lokalne w projektach i czacie (kod wlasny, stdlib).

Indeks odwrocony budowany w pamieci z projektow JSON IR (Game/App
Builder) i historii czatu; zapytania kompaktowe jak project_query:
filtry zrodla/rodzaju, limit i projekcja pol zamiast calych
dokumentow. Normalizacja bez znakow diakrytycznych (PL), dopasowanie
prefiksowe tokenow, ranking TF z premia za tytul. Sekrety nie trafiaja
do indeksu: klucze sekretow sa pomijane przy ekstrakcji tekstu.
"""
from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from collections import Counter, defaultdict

SOURCES = ("game", "app", "chat")
SECRET_KEYS = {"password", "token", "secret", "api_key", "apikey"}
_TEXT_KEYS = ("title", "name", "text", "label", "description", "id",
              "archetype", "type", "speaker")
_COLLECTIONS = ("scenes", "screens", "nodes", "assets", "choices",
                "forms", "data_models", "variables")
_TOKEN = re.compile(r"[a-z0-9]+")


def normalize(text: str) -> str:
    plain = unicodedata.normalize(
        "NFKD", text.replace("ł", "l").replace("Ł", "L"))
    plain = "".join(c for c in plain if not unicodedata.combining(c))
    return plain.lower()


def tokenize(text: str) -> list[str]:
    return _TOKEN.findall(normalize(text))


def _collect_text(node, out: list[str]) -> None:
    if isinstance(node, dict):
        for key, value in node.items():
            if key.lower() in SECRET_KEYS:
                continue
            if key in _TEXT_KEYS and isinstance(value, str):
                out.append(value)
            else:
                _collect_text(value, out)
    elif isinstance(node, list):
        for item in node:
            _collect_text(item, out)


def project_document(kind: str, project_id: str, doc: dict) -> dict:
    """Dokument indeksu z projektu JSON IR (game/app)."""
    if kind not in ("game", "app"):
        raise ValueError("kind: game|app")
    project = doc.get("project", {}) if isinstance(doc, dict) else {}
    parts: list[str] = []
    for name in _COLLECTIONS:
        _collect_text(doc.get(name, []), parts)
    return {"source": kind, "id": project_id,
            "title": project.get("title", project_id),
            "archetype": project.get("archetype", ""),
            "text": " ".join(parts)}


def chat_documents(messages: list[dict]) -> list[dict]:
    """Dokumenty indeksu z historii czatu (role user/assistant)."""
    docs = []
    for i, message in enumerate(messages):
        role = message.get("role")
        if role not in ("user", "assistant"):
            continue
        docs.append({"source": "chat", "id": f"chat-{i}",
                     "title": role, "archetype": role,
                     "text": str(message.get("text", ""))})
    return docs


class SearchIndex:
    """Indeks odwrocony: token -> {doc_id: czestosc}."""

    def __init__(self) -> None:
        self.docs: dict[str, dict] = {}
        self.postings: dict[str, dict[str, int]] = defaultdict(dict)
        self.title_tokens: dict[str, set[str]] = {}

    def add(self, doc: dict) -> None:
        if doc["source"] not in SOURCES:
            raise ValueError(f"nieznane zrodlo: {doc['source']}")
        key = f"{doc['source']}:{doc['id']}"
        if key in self.docs:
            self.remove(doc["source"], doc["id"])
        self.docs[key] = doc
        self.title_tokens[key] = set(tokenize(doc.get("title", "")))
        counts = Counter(tokenize(doc.get("title", "") + " " +
                                  doc.get("text", "")))
        for token, count in counts.items():
            self.postings[token][key] = count

    def remove(self, source: str, doc_id: str) -> bool:
        key = f"{source}:{doc_id}"
        if key not in self.docs:
            return False
        del self.docs[key]
        self.title_tokens.pop(key, None)
        for token in list(self.postings):
            self.postings[token].pop(key, None)
            if not self.postings[token]:
                del self.postings[token]
        return True

    def __len__(self) -> int:
        return len(self.docs)

    def state_hash(self) -> str:
        payload = json.dumps(sorted(self.docs), ensure_ascii=False)
        return hashlib.sha256(payload.encode("utf-8")).hexdigest()

    def search(self, query: str, source: str | None = None,
               limit: int = 20, fields: tuple[str, ...] | None = None,
               snippet_chars: int = 120) -> list[dict]:
        """Zapytanie kompaktowe: wszystkie tokeny (prefiks), ranking TF.

        Wynik: source/id/title/score/snippet (+archetype); fields
        ogranicza zwracane pola. Puste zapytanie = brak wynikow.
        """
        terms = tokenize(query)
        if not terms or limit <= 0:
            return []
        if source is not None and source not in SOURCES:
            raise ValueError(f"nieznane zrodlo: {source}")
        scores: Counter[str] = Counter()
        matched: dict[str, set[str]] = defaultdict(set)
        for term in terms:
            for token, posting in self.postings.items():
                if not token.startswith(term):
                    continue
                for key, count in posting.items():
                    if source and self.docs[key]["source"] != source:
                        continue
                    scores[key] += count
                    matched[key].add(term)
                    if any(t.startswith(term)
                           for t in self.title_tokens.get(key, ())):
                        scores[key] += 3  # premia za tytul
        results = []
        for key, score in scores.items():
            if matched[key] != set(terms):
                continue  # AND: kazdy token zapytania musi trafic
            doc = self.docs[key]
            text = doc.get("text", "")
            snippet = text[:snippet_chars]
            row = {"source": doc["source"], "id": doc["id"],
                   "title": doc.get("title", ""),
                   "archetype": doc.get("archetype", ""),
                   "score": score, "snippet": snippet}
            if fields:
                row = {f: row[f] for f in fields if f in row}
            results.append(row)
        results.sort(key=lambda r: (-r.get("score", 0),
                                    r.get("source", ""), r.get("id", "")))
        return results[:limit]


def build_index(projects: list[tuple[str, str, dict]],
                messages: list[dict]) -> SearchIndex:
    """Indeks z projektow (kind, id, JSON IR) i historii czatu."""
    index = SearchIndex()
    for kind, project_id, doc in projects:
        index.add(project_document(kind, project_id, doc))
    for doc in chat_documents(messages):
        index.add(doc)
    return index
