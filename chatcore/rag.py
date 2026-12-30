#!/usr/bin/env python3
"""Lekki indeks wektorowy RAG + pamięć (kod własny, fala 2).

Własny zamiennik zgodny z projektem dla MaxKB (GPL-3.0), chroma,
milvus, ragflow, FastGPT/dify (NOASSERTION/modyfikowana licencja),
reor/honcho (AGPL-3.0) — nic z nich nie kopiujemy. Implementacja:
stdlib, embeddingi haszujące (bag-of-words + bigramy, normalizacja PL),
podział na fragmenty, podobieństwo kosinusowe, zapis/odczyt JSON.
Kontrakty: RagIndex i MemoryStore z chatcore/contracts.py.
Na telefonie ten sam kontrakt podepnie embeddingi GGUF po intake.
"""
import hashlib
import json
import math
import re
import unicodedata

_DIM = 256
_TOKEN = re.compile(r"[a-ząćęłńóśźż0-9]+", re.IGNORECASE)


def _fold(text):
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


def embed(text, dim=_DIM):
    """Deterministyczny embedding haszujący; zwraca listę float (norma 1)."""
    tokens = _TOKEN.findall(_fold(text))
    vec = [0.0] * dim
    # lekki stemming PL: rdzeń 6 znaków łączy odmiany (wystawa/wystawy)
    stems = [t[:6] for t in tokens]
    feats = tokens + stems + [f"{a} {b}" for a, b in zip(stems, stems[1:])]
    for feat in feats:
        h = int(hashlib.sha256(feat.encode()).hexdigest()[:8], 16)
        vec[h % dim] += 1.0 if (h >> 8) & 1 else -1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def _cosine(a, b):
    return sum(x * y for x, y in zip(a, b))


def chunk_text(text, size=600, overlap=100):
    text = text.strip()
    if len(text) <= size:
        return [text] if text else []
    chunks, start = [], 0
    while start < len(text):
        end = min(start + size, len(text))
        if end < len(text):
            cut = text.rfind(". ", start, end)
            if cut > start + size // 2:
                end = cut + 1
        chunks.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return [c for c in chunks if c]


class RagIndex:
    """Indeks fragmentów dokumentów z wyszukiwaniem semantycznym."""

    def __init__(self):
        self._chunks = []  # {doc_id, idx, text, vec, meta}

    def add_document(self, doc_id, text, meta=None):
        self.remove_document(doc_id)
        for i, chunk in enumerate(chunk_text(text)):
            self._chunks.append({"doc_id": doc_id, "idx": i, "text": chunk,
                                 "vec": embed(chunk), "meta": meta or {}})

    def remove_document(self, doc_id):
        self._chunks = [c for c in self._chunks if c["doc_id"] != doc_id]

    def search(self, query, limit=5):
        q = embed(query)
        scored = sorted(
            ({"doc_id": c["doc_id"], "idx": c["idx"], "text": c["text"],
              "meta": c["meta"], "score": round(_cosine(q, c["vec"]), 4)}
             for c in self._chunks),
            key=lambda r: -r["score"])
        return scored[:limit]

    def __len__(self):
        return len(self._chunks)

    def save(self, path):
        with open(path, "w", encoding="utf-8") as f:
            json.dump({"format": "chatplus-rag/1", "chunks": self._chunks},
                      f, ensure_ascii=False)

    @classmethod
    def load(cls, path):
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if data.get("format") != "chatplus-rag/1":
            raise ValueError("nieznany format indeksu RAG")
        idx = cls()
        idx._chunks = data["chunks"]
        return idx


class MemoryStore:
    """Pamięć agenta na tym samym indeksie (kontrakt MemoryStore)."""

    def __init__(self):
        self._index = RagIndex()
        self._seq = 0

    def remember(self, text, meta=None):
        self._seq += 1
        mem_id = f"mem-{self._seq}"
        self._index.add_document(mem_id, text, meta or {})
        return mem_id

    def recall(self, query, limit=5):
        return self._index.search(query, limit)

    def forget(self, mem_id):
        self._index.remove_document(mem_id)
