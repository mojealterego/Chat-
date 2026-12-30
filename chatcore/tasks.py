"""Zadania i przypomnienia lokalne (offline-first).

Model odpowiednika ekranu Zadania w Androidzie: lista zadan,
terminy ISO, priorytety, powtarzalnosc, plan powiadomien.
Powiadomienia sa kontraktem: kanal, uprawnienie
POST_NOTIFICATIONS i harmonogram (WorkManager/AlarmManager na
urzadzeniu); nic nie wychodzi poza urzadzenie, sekrety odrzucane.
"""
from __future__ import annotations

import hashlib
import json
import re
import uuid
from dataclasses import asdict, dataclass, field
from datetime import date, datetime, time, timedelta

PRIORITIES = ("low", "normal", "high")
RECURRENCES = ("none", "daily", "weekly", "monthly")
MAX_TASKS = 1000
MAX_TITLE = 200
_SECRET = re.compile(r"(api[_-]?key|haslo|password|token|secret)\s*[:=]",
                     re.IGNORECASE)

NOTIFICATION_CONTRACT = {
    "channel_id": "chatplus_tasks",
    "permission": "android.permission.POST_NOTIFICATIONS",
    "scheduler": "WorkManager (elastyczne) / AlarmManager (dokladne "
                 "tylko za zgoda SCHEDULE_EXACT_ALARM)",
    "offline": True,
}


def _parse_due(value):
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        return value
    if isinstance(value, date):
        return datetime.combine(value, time(9, 0))
    text = str(value).strip()
    if len(text) == 10:
        return datetime.combine(date.fromisoformat(text), time(9, 0))
    try:
        return datetime.fromisoformat(text)
    except ValueError:
        return datetime.combine(date.fromisoformat(text), time(9, 0))


@dataclass
class Task:
    title: str
    due: str | None = None          # ISO datetime albo data
    priority: str = "normal"
    recurrence: str = "none"
    remind_minutes: int = 60       # przypomnienie przed terminem
    done: bool = False
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:12])
    created: str = field(
        default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    completed: str | None = None

    def due_dt(self):
        return _parse_due(self.due)


class TaskList:
    def __init__(self, tasks=None):
        self._tasks = list(tasks or [])

    def add(self, title, due=None, priority="normal",
            recurrence="none", remind_minutes=60):
        title = (title or "").strip()
        if not title or len(title) > MAX_TITLE:
            raise ValueError("tytul pusty albo za dlugi")
        if _SECRET.search(title):
            raise ValueError("sekret w tytule zadania")
        if priority not in PRIORITIES:
            raise ValueError("nieznany priorytet")
        if recurrence not in RECURRENCES:
            raise ValueError("nieznana powtarzalnosc")
        if not (0 <= int(remind_minutes) <= 60 * 24 * 30):
            raise ValueError("przypomnienie poza zakresem")
        parsed = _parse_due(due)  # walidacja formatu
        if len(self._tasks) >= MAX_TASKS:
            raise ValueError("limit zadan")
        task = Task(title=title,
                    due=parsed.isoformat(timespec="minutes")
                    if parsed else None,
                    priority=priority, recurrence=recurrence,
                    remind_minutes=int(remind_minutes))
        self._tasks.append(task)
        return task

    def _get(self, task_id):
        for task in self._tasks:
            if task.id == task_id:
                return task
        raise KeyError(task_id)

    def complete(self, task_id, now=None):
        """Ukonczenie; powtarzalne tworzy nastepne wystapienie."""
        task = self._get(task_id)
        now = now or datetime.now()
        task.done = True
        task.completed = now.isoformat(timespec="seconds")
        nxt = None
        if task.recurrence != "none" and task.due_dt():
            due = task.due_dt()
            if task.recurrence == "daily":
                due += timedelta(days=1)
            elif task.recurrence == "weekly":
                due += timedelta(weeks=1)
            else:  # monthly: ten sam dzien nastepnego miesiaca
                month = due.month % 12 + 1
                year = due.year + (due.month == 12)
                day = min(due.day, [31, 29 if year % 4 == 0 and
                           (year % 100 != 0 or year % 400 == 0)
                           else 28, 31, 30, 31, 30, 31, 31, 30, 31,
                           30, 31][month - 1])
                due = due.replace(year=year, month=month, day=day)
            nxt = self.add(task.title, due=due,
                           priority=task.priority,
                           recurrence=task.recurrence,
                           remind_minutes=task.remind_minutes)
        return nxt

    def reopen(self, task_id):
        task = self._get(task_id)
        task.done = False
        task.completed = None
        return task

    def delete(self, task_id, confirm=None):
        if confirm != "USUN":
            raise PermissionError("usuwanie wymaga potwierdzenia USUN")
        before = len(self._tasks)
        self._tasks = [t for t in self._tasks if t.id != task_id]
        return len(self._tasks) != before

    def list(self, now=None):
        """Aktywne najpierw: zalegle, dzis, nadchodzace, bez terminu;
        w grupie priorytet high>normal>low, potem termin."""
        now = now or datetime.now()
        rank = {"high": 0, "normal": 1, "low": 2}

        def key(task):
            due = task.due_dt()
            if task.done:
                group = 4
            elif due is None:
                group = 3
            elif due < now:
                group = 0
            elif due.date() == now.date():
                group = 1
            else:
                group = 2
            return (group, rank[task.priority],
                    due or datetime.max, task.created)

        return [asdict(t) for t in sorted(self._tasks, key=key)]

    def buckets(self, now=None):
        now = now or datetime.now()
        out = {"overdue": [], "today": [], "upcoming": [],
               "no_due": [], "done": []}
        for item in self.list(now):
            task = self._get(item["id"])
            due = task.due_dt()
            if task.done:
                out["done"].append(item)
            elif due is None:
                out["no_due"].append(item)
            elif due < now:
                out["overdue"].append(item)
            elif due.date() == now.date():
                out["today"].append(item)
            else:
                out["upcoming"].append(item)
        return out

    def reminder_plan(self, now=None):
        """Plan powiadomien: aktywne zadania z terminem, czas
        przypomnienia = termin - remind_minutes; przeszle oznaczone
        jako natychmiastowe (zalegle), kontrakt kanalu dolaczony."""
        now = now or datetime.now()
        plan = []
        for task in self._tasks:
            due = task.due_dt()
            if task.done or due is None:
                continue
            at = due - timedelta(minutes=task.remind_minutes)
            plan.append({
                "task_id": task.id, "title": task.title,
                "due": due.isoformat(timespec="minutes"),
                "remind_at": at.isoformat(timespec="minutes"),
                "immediate": at <= now,
                "channel_id": NOTIFICATION_CONTRACT["channel_id"],
            })
        return sorted(plan, key=lambda p: p["remind_at"])

    def export(self):
        return {"version": 1,
                "tasks": [asdict(t) for t in self._tasks]}

    @classmethod
    def import_(cls, data):
        if not isinstance(data, dict) or data.get("version") != 1:
            raise ValueError("nieznana wersja eksportu zadan")
        tasks = []
        for item in data.get("tasks", []):
            task = Task(**{k: item[k] for k in item
                           if k in Task.__dataclass_fields__})
            if _SECRET.search(task.title):
                raise ValueError("sekret w imporcie zadan")
            tasks.append(task)
        return cls(tasks[:MAX_TASKS])

    def state_hash(self):
        raw = json.dumps(self.export(), sort_keys=True,
                         ensure_ascii=False)
        return hashlib.sha256(raw.encode()).hexdigest()
