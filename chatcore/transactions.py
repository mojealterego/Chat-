"""Dziennik transakcji JSON IR: migawki, undo/redo, hash stanu.

Wzorzec z intake PDF (docs/PDF-SILNIK-I-BRIDGE-SCALENIE.md), kod wlasny.
Dziala dla projektow Game i App Buildera (dokument = dict JSON IR).
"""
import copy
import hashlib
import json


def state_hash(doc):
    canonical = json.dumps(doc, sort_keys=True, ensure_ascii=False,
                           separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


class ProjectJournal:
    def __init__(self, initial, kind="game"):
        if kind not in ("game", "app"):
            raise ValueError("kind musi byc game albo app")
        if not isinstance(initial, dict):
            raise ValueError("dokument JSON IR musi byc obiektem")
        self.kind = kind
        self._state = copy.deepcopy(initial)
        self._undo = []
        self._redo = []
        self.entries = []
        self._seq = 0
        self._record("init", "system", None, state_hash(self._state))

    @property
    def state(self):
        return copy.deepcopy(self._state)

    @property
    def hash(self):
        return state_hash(self._state)

    def _record(self, label, actor, before, after):
        self._seq += 1
        prev = self.entries[-1]["entry_hash"] if self.entries else "0" * 64
        entry = {"seq": self._seq, "label": label, "actor": actor,
                 "before": before, "after": after, "prev": prev}
        entry["entry_hash"] = state_hash(entry)
        self.entries.append(entry)
        return entry

    def apply(self, label, new_doc, actor="user"):
        if not isinstance(new_doc, dict):
            raise ValueError("dokument JSON IR musi byc obiektem")
        before = self.hash
        self._undo.append(copy.deepcopy(self._state))
        self._redo.clear()
        self._state = copy.deepcopy(new_doc)
        return self._record(label, actor, before, self.hash)

    def undo(self, actor="user"):
        if not self._undo:
            return None
        before = self.hash
        self._redo.append(copy.deepcopy(self._state))
        self._state = self._undo.pop()
        self._record("undo", actor, before, self.hash)
        return self.state

    def redo(self, actor="user"):
        if not self._redo:
            return None
        before = self.hash
        self._undo.append(copy.deepcopy(self._state))
        self._state = self._redo.pop()
        self._record("redo", actor, before, self.hash)
        return self.state

    def verify(self):
        prev = "0" * 64
        for entry in self.entries:
            if entry["prev"] != prev:
                return False
            body = {k: v for k, v in entry.items() if k != "entry_hash"}
            if state_hash(body) != entry["entry_hash"]:
                return False
            prev = entry["entry_hash"]
        return bool(self.entries) and self.entries[-1]["after"] == self.hash

    def export(self):
        return {"kind": self.kind, "state": self.state,
                "entries": copy.deepcopy(self.entries)}

    @classmethod
    def import_(cls, data):
        journal = cls(data["state"], kind=data.get("kind", "game"))
        journal.entries = copy.deepcopy(data["entries"])
        journal._seq = journal.entries[-1]["seq"] if journal.entries else 0
        if not journal.verify():
            raise ValueError("dziennik transakcji: lancuch hashy niezgodny")
        return journal
