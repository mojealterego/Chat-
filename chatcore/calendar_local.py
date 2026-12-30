"""Kalendarz lokalny (offline-first).

Model odpowiednika ekranu Kalendarz w Androidzie: wydarzenia
z poczatkiem/koncem ISO, calodniowe, powtarzalnosc
(dzienna/tygodniowa/miesieczna/roczna, opcjonalnie do daty albo
liczby wystapien), rozwijanie wystapien w zakresie, wykrywanie
konfliktow (nakladanie sie wystapien roznych wydarzen) i wolne
okna w dniu. Nic nie wychodzi poza urzadzenie, sekrety
odrzucane, usuwanie za potwierdzeniem USUN.
"""
from __future__ import annotations

import hashlib
import json
import re
import uuid
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, time, timedelta

RECURRENCES = ("none", "daily", "weekly", "monthly", "yearly")
MAX_EVENTS = 2000
MAX_TITLE = 200
MAX_OCCURRENCES = 500
_SECRET = re.compile(r"(api[_-]?key|haslo|password|token|secret)\s*[:=]",
                     re.IGNORECASE)


def _parse_dt(value, all_day=False):
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return datetime.combine(value, time(0, 0))
    text = str(value).strip()
    if len(text) == 10:
        return datetime.combine(date.fromisoformat(text), time(0, 0))
    return datetime.fromisoformat(text)


def _shift(dt, recurrence, steps=1):
    if recurrence == "daily":
        return dt + timedelta(days=steps)
    if recurrence == "weekly":
        return dt + timedelta(weeks=steps)
    months = steps if recurrence == "monthly" else 12 * steps
    total = (dt.year * 12 + dt.month - 1) + months
    year, month = total // 12, total % 12 + 1
    leap = year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
    last = [31, 29 if leap else 28, 31, 30, 31, 30,
            31, 31, 30, 31, 30, 31][month - 1]
    return dt.replace(year=year, month=month, day=min(dt.day, last))


@dataclass
class Event:
    title: str
    start: str                       # ISO datetime albo data
    end: str | None = None           # domyslnie start + 1 h
    all_day: bool = False
    recurrence: str = "none"
    until: str | None = None         # ostatnia data wystapienia
    count: int | None = None         # albo liczba wystapien
    location: str = ""
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    created: str = field(
        default_factory=lambda: datetime.now().isoformat(timespec="seconds"))

    def start_dt(self):
        return _parse_dt(self.start)

    def end_dt(self):
        if self.end:
            return _parse_dt(self.end)
        if self.all_day:
            return self.start_dt() + timedelta(days=1)
        return self.start_dt() + timedelta(hours=1)

    def duration(self):
        return self.end_dt() - self.start_dt()


class Calendar:
    def __init__(self, events=None):
        self._events = list(events or [])

    def add(self, title, start, end=None, all_day=False,
            recurrence="none", until=None, count=None, location=""):
        title = (title or "").strip()
        location = (location or "").strip()
        if not title or len(title) > MAX_TITLE:
            raise ValueError("tytul pusty albo za dlugi")
        if _SECRET.search(title) or _SECRET.search(location):
            raise ValueError("sekret w wydarzeniu")
        if recurrence not in RECURRENCES:
            raise ValueError("nieznana powtarzalnosc")
        if count is not None and not (1 <= int(count) <= MAX_OCCURRENCES):
            raise ValueError("liczba wystapien poza zakresem")
        if recurrence == "none" and (until or count):
            raise ValueError("until/count tylko dla powtarzalnych")
        start_dt = _parse_dt(start)
        if all_day:
            start_dt = datetime.combine(start_dt.date(), time(0, 0))
        end_dt = _parse_dt(end) if end else None
        if end_dt is not None and end_dt <= start_dt:
            raise ValueError("koniec nie po poczatku")
        until_dt = _parse_dt(until) if until else None
        if until_dt is not None and until_dt < start_dt:
            raise ValueError("until przed poczatkiem")
        if len(self._events) >= MAX_EVENTS:
            raise ValueError("limit wydarzen")
        event = Event(
            title=title,
            start=start_dt.isoformat(timespec="minutes"),
            end=end_dt.isoformat(timespec="minutes") if end_dt else None,
            all_day=bool(all_day), recurrence=recurrence,
            until=until_dt.isoformat(timespec="minutes")
            if until_dt else None,
            count=int(count) if count is not None else None,
            location=location)
        self._events.append(event)
        return event

    def _get(self, event_id):
        for event in self._events:
            if event.id == event_id:
                return event
        raise KeyError(event_id)

    def delete(self, event_id, confirm=None):
        if confirm != "USUN":
            raise PermissionError("usuwanie wymaga potwierdzenia USUN")
        before = len(self._events)
        self._events = [e for e in self._events if e.id != event_id]
        return len(self._events) != before

    def occurrences(self, range_start, range_end):
        """Wystapienia przecinajace zakres [range_start, range_end),
        posortowane; powtarzalne rozwijane z limitem."""
        lo, hi = _parse_dt(range_start), _parse_dt(range_end)
        if hi <= lo:
            raise ValueError("pusty zakres")
        out = []
        for event in self._events:
            start, dur = event.start_dt(), event.duration()
            until = _parse_dt(event.until) if event.until else None
            step = 0
            while step < MAX_OCCURRENCES:
                if event.count is not None and step >= event.count:
                    break
                occ_start = start if step == 0 else _shift(
                    start, event.recurrence, step)
                if until is not None and occ_start > until:
                    break
                if occ_start >= hi and event.recurrence != "none":
                    # dalsze wystapienia tylko pozniej
                    if occ_start >= hi:
                        break
                occ_end = occ_start + dur
                if occ_start < hi and occ_end > lo:
                    out.append({
                        "event_id": event.id, "title": event.title,
                        "start": occ_start.isoformat(timespec="minutes"),
                        "end": occ_end.isoformat(timespec="minutes"),
                        "all_day": event.all_day,
                        "recurrence": event.recurrence,
                        "location": event.location,
                        "occurrence": step,
                    })
                if event.recurrence == "none":
                    break
                step += 1
        return sorted(out, key=lambda o: (o["start"], o["title"]))

    def day(self, day):
        start = datetime.combine(_parse_dt(day).date(), time(0, 0))
        return self.occurrences(start, start + timedelta(days=1))

    def conflicts(self, range_start, range_end):
        """Pary nakladajacych sie wystapien roznych wydarzen."""
        occ = self.occurrences(range_start, range_end)
        pairs = []
        for i, a in enumerate(occ):
            for b in occ[i + 1:]:
                if b["start"] >= a["end"]:
                    break
                if a["event_id"] == b["event_id"]:
                    continue
                if a["start"] < b["end"] and b["start"] < a["end"]:
                    pairs.append({"a": a, "b": b})
        return pairs

    def free_slots(self, day, min_minutes=30,
                   day_start="08:00", day_end="20:00"):
        """Wolne okna w dniu miedzy zajetymi wystapieniami."""
        base = datetime.combine(_parse_dt(day).date(), time(0, 0))
        lo = base + timedelta(
            hours=int(day_start[:2]), minutes=int(day_start[3:5]))
        hi = base + timedelta(
            hours=int(day_end[:2]), minutes=int(day_end[3:5]))
        busy = []
        for occ in self.day(base):
            if occ["all_day"]:
                continue
            s = max(_parse_dt(occ["start"]), lo)
            e = min(_parse_dt(occ["end"]), hi)
            if e > s:
                busy.append((s, e))
        busy.sort()
        slots, cursor = [], lo
        for s, e in busy:
            if s > cursor and (s - cursor) >= timedelta(
                    minutes=min_minutes):
                slots.append({
                    "start": cursor.isoformat(timespec="minutes"),
                    "end": s.isoformat(timespec="minutes"),
                    "minutes": int((s - cursor).total_seconds() // 60)})
            cursor = max(cursor, e)
        if hi > cursor and (hi - cursor) >= timedelta(
                minutes=min_minutes):
            slots.append({
                "start": cursor.isoformat(timespec="minutes"),
                "end": hi.isoformat(timespec="minutes"),
                "minutes": int((hi - cursor).total_seconds() // 60)})
        return slots

    def list(self):
        return [asdict(e) for e in sorted(
            self._events, key=lambda e: (e.start, e.title))]

    def export(self):
        return {"version": 1,
                "events": [asdict(e) for e in self._events]}

    @classmethod
    def import_(cls, data):
        if not isinstance(data, dict) or data.get("version") != 1:
            raise ValueError("nieznana wersja eksportu kalendarza")
        events = []
        for item in data.get("events", []):
            event = Event(**{k: item[k] for k in item
                             if k in Event.__dataclass_fields__})
            if _SECRET.search(event.title) or _SECRET.search(
                    event.location):
                raise ValueError("sekret w imporcie kalendarza")
            if event.recurrence not in RECURRENCES:
                raise ValueError("nieznana powtarzalnosc w imporcie")
            if event.end_dt() <= event.start_dt():
                raise ValueError("koniec nie po poczatku w imporcie")
            events.append(event)
        return cls(events[:MAX_EVENTS])

    def state_hash(self):
        raw = json.dumps(self.export(), sort_keys=True,
                         ensure_ascii=False)
        return hashlib.sha256(raw.encode()).hexdigest()
