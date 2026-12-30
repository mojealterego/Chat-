"""Pulpit dnia Chat+: agregacja zadan, kalendarza, notatek,
projektow i statusu bramek wydania w jedno podsumowanie.

Kod wlasny, czysty stdlib, offline. Pulpit niczego nie zmienia
w zrodlach - tylko czyta ich publiczne API (buckets/list/day/
conflicts/free_slots/tags). Sekrety nie trafiaja do podsumowania:
tytuly przechodza przez filtr sekretow, trafione sa maskowane.
"""
from __future__ import annotations

import hashlib
import json
import re
from dataclasses import asdict, is_dataclass
from datetime import datetime, timedelta

_SECRET = re.compile(
    r"(?i)(password|haslo|token|secret|api[_-]?key)\s*[:=]")

# Bramki wydania: stan znany z docs/WYDANIE.md i release_gate.
# Pulpit przyjmuje nadpisanie z zewnatrz (np. wynik release_gate),
# domyslny stan nie udaje swiezego sprawdzenia.
DEFAULT_GATES = [
    {"id": "testy", "status": "passed"},
    {"id": "ai_policy", "status": "passed"},
    {"id": "notice", "status": "passed"},
    {"id": "prywatnosc", "status": "passed"},
    {"id": "dostepnosc", "status": "passed"},
    {"id": "wydajnosc", "status": "passed"},
    {"id": "16kb", "status": "waiting"},
    {"id": "urzadzenie", "status": "waiting"},
    {"id": "wagi_gguf", "status": "waiting"},
    {"id": "ndk", "status": "waiting"},
]
GATE_STATUSES = ("passed", "waiting", "failed")


def _safe_title(title) -> str:
    text = str(title or "")
    return "[ukryte]" if _SECRET.search(text) else text


def _project_dict(meta) -> dict:
    data = asdict(meta) if is_dataclass(meta) else dict(meta)
    return {
        "kind": str(data.get("kind", "")),
        "id": str(data.get("id", "")),
        "title": _safe_title(data.get("title", "")),
        "archetype": str(data.get("archetype", "")),
        "size": int(data.get("size", 0) or 0),
    }


def _gates(gates) -> dict:
    items = []
    for gate in (DEFAULT_GATES if gates is None else gates):
        status = str(gate.get("status", "waiting"))
        if status not in GATE_STATUSES:
            raise ValueError(f"nieznany status bramki: {status}")
        items.append({"id": str(gate.get("id", "")),
                      "status": status})
    counts = {s: sum(1 for g in items if g["status"] == s)
              for s in GATE_STATUSES}
    return {"total": len(items), **counts, "items": items}


def day_dashboard(now=None, tasks=None, calendar=None, notes=None,
                  projects=None, gates=None, limit=5) -> dict:
    """Podsumowanie dnia; kazde zrodlo opcjonalne (brak = puste).

    projects: lista metadanych (ProjectMeta albo slowniki) obu
    rodzajow game/app. limit: maks. pozycji na sekcje.
    """
    now = now or datetime.now()
    limit = max(0, int(limit))
    today = now.date()
    tomorrow = today + timedelta(days=1)

    buckets = tasks.buckets(now) if tasks is not None else {
        "overdue": [], "today": [], "upcoming": [],
        "no_due": [], "done": []}
    task_section = {
        name: [{"id": t["id"], "title": _safe_title(t["title"]),
                "due": t.get("due"), "priority": t["priority"]}
               for t in items[:limit]]
        for name, items in buckets.items()}
    task_counts = {name: len(items)
                   for name, items in buckets.items()}

    events_today = calendar.day(today) if calendar else []
    events_tomorrow = calendar.day(tomorrow) if calendar else []
    conflicts = (calendar.conflicts(
        datetime.combine(today, datetime.min.time()),
        datetime.combine(tomorrow + timedelta(days=1),
                         datetime.min.time()))
        if calendar else [])
    free = calendar.free_slots(today) if calendar else []

    def event_view(occ):
        return {"event_id": occ["event_id"],
                "title": _safe_title(occ["title"]),
                "start": occ["start"], "end": occ["end"],
                "all_day": occ["all_day"],
                "location": _safe_title(occ.get("location", ""))}

    note_items = notes.list() if notes is not None else []
    pinned = [n for n in note_items if n.get("pinned")]

    def note_view(note):
        return {"id": note["id"],
                "title": _safe_title(note["title"]),
                "tags": list(note.get("tags", [])),
                "pinned": bool(note.get("pinned"))}

    project_items = [_project_dict(p) for p in (projects or [])]
    game = [p for p in project_items if p["kind"] == "game"]
    app = [p for p in project_items if p["kind"] == "app"]

    gate_section = _gates(gates)

    attention = []
    for task in task_section["overdue"]:
        attention.append({"kind": "task_overdue",
                          "title": task["title"],
                          "priority": task["priority"]})
    for pair in conflicts[:limit]:
        attention.append({
            "kind": "event_conflict",
            "title": _safe_title(pair["a"]["title"]),
            "with": _safe_title(pair["b"]["title"]),
            "start": pair["a"]["start"]})
    for task in task_section["today"]:
        if task["priority"] == "high":
            attention.append({"kind": "task_today_high",
                              "title": task["title"],
                              "priority": "high"})
    for gate in gate_section["items"]:
        if gate["status"] == "failed":
            attention.append({"kind": "gate_failed",
                              "title": gate["id"]})

    summary = {
        "date": today.isoformat(),
        "generated_at": now.isoformat(timespec="minutes"),
        "tasks": {"counts": task_counts, **task_section},
        "calendar": {
            "today": [event_view(o) for o in events_today[:limit]],
            "today_count": len(events_today),
            "tomorrow": [event_view(o)
                         for o in events_tomorrow[:limit]],
            "tomorrow_count": len(events_tomorrow),
            "conflicts": len(conflicts),
            "free_slots": free[:limit],
        },
        "notes": {
            "count": len(note_items),
            "pinned_count": len(pinned),
            "pinned": [note_view(n) for n in pinned[:limit]],
            "recent": [note_view(n) for n in note_items[:limit]],
            "tags": (notes.tags()[:limit]
                     if notes is not None else []),
        },
        "projects": {
            "game_count": len(game),
            "app_count": len(app),
            "game": game[:limit],
            "app": app[:limit],
        },
        "gates": gate_section,
        "attention": attention[:limit * 2],
    }
    summary["state_hash"] = dashboard_hash(summary)
    return summary


def dashboard_hash(summary: dict) -> str:
    """Hash tresci pulpitu bez pola state_hash i czasu generacji."""
    payload = {k: v for k, v in summary.items()
               if k not in ("state_hash", "generated_at")}
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(raw.encode()).hexdigest()
