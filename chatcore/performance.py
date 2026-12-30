"""Wydajnosc i termika Chat+ (kod wlasny, stdlib, offline).

Budzety modulow (czas operacji lokalnej, pamiec robocza, rozmiar
danych modulu), straznik termiczny zgodny kontraktem z Android
ADPF (PowerManager thermal status + thermal headroom) oraz
benchmark smoke operacji lokalnych chatcore. Prawdziwe pomiary
urzadzenia (Perfetto, ADPF na telefonie) dochodza na sprzecie;
tu egzekwujemy budzety i decyzje degradacji fail-safe.
"""
from __future__ import annotations

import hashlib
import json
import time
import tracemalloc
from dataclasses import dataclass
from enum import Enum


@dataclass(frozen=True)
class ModuleBudget:
    module: str
    time_ms: float        # budzet jednej operacji lokalnej (p95 cel)
    memory_mb: float      # budzet pamieci roboczej operacji
    size_mb: float        # budzet rozmiaru danych/assetow modulu


BUDGETS = {
    b.module: b for b in [
        ModuleBudget("czat", 50, 64, 50),
        ModuleBudget("agenci", 200, 128, 50),
        ModuleBudget("gamebuilder", 500, 256, 150),
        ModuleBudget("appbuilder", 500, 256, 100),
        ModuleBudget("foto", 1000, 384, 500),
        ModuleBudget("wideo", 2000, 512, 2000),
        ModuleBudget("glos", 300, 192, 300),
        ModuleBudget("modele", 100, 1024, 4000),
        ModuleBudget("rag", 100, 128, 200),
        ModuleBudget("integracja", 100, 64, 20),
    ]
}

TOTAL_SIZE_BUDGET_MB = 150.0  # APK bez wag modeli i danych uzytkownika


def check_budget(module, time_ms=None, memory_mb=None, size_mb=None):
    """Zwraca liste naruszen budzetu; nieznany modul = naruszenie."""
    b = BUDGETS.get(module)
    if b is None:
        return [f"nieznany modul: {module}"]
    out = []
    if time_ms is not None and time_ms > b.time_ms:
        out.append(f"{module}: czas {time_ms:.1f} ms > budzet {b.time_ms} ms")
    if memory_mb is not None and memory_mb > b.memory_mb:
        out.append(f"{module}: pamiec {memory_mb:.1f} MB > budzet {b.memory_mb} MB")
    if size_mb is not None and size_mb > b.size_mb:
        out.append(f"{module}: rozmiar {size_mb:.1f} MB > budzet {b.size_mb} MB")
    return out


class ThermalStatus(Enum):
    """Odpowiednik Android PowerManager.THERMAL_STATUS_* (ADPF)."""
    NONE = 0
    LIGHT = 1
    MODERATE = 2
    SEVERE = 3
    CRITICAL = 4
    EMERGENCY = 5
    SHUTDOWN = 6

    @classmethod
    def from_android(cls, value):
        try:
            return cls(int(value))
        except (ValueError, TypeError):
            return cls.SEVERE  # fail-safe: nieznany stan = degradacja


class Workload(Enum):
    LIGHT = "light"    # UI, walidacja, listy
    MEDIUM = "medium"  # RAG, foto wsadowe, TTS
    HEAVY = "heavy"    # inferencja LLM, eksport wideo/Godot


@dataclass(frozen=True)
class ThermalDecision:
    action: str        # allow | degrade | pause
    reason: str
    max_threads: int   # wskazowka dla silnika (ADPF hint session)


def thermal_decision(status, workload, headroom=None):
    """Kontrakt straznika termicznego ADPF.

    headroom: PowerManager.getThermalHeadroom() 0.0-1.0+ (prog
    throttlingu = 1.0); None = brak odczytu na urzadzeniu.
    """
    if isinstance(status, (int, str)):
        status = ThermalStatus.from_android(status)
    if headroom is not None and headroom >= 1.0 and status.value < 3:
        status = ThermalStatus.SEVERE
    if status in (ThermalStatus.EMERGENCY, ThermalStatus.SHUTDOWN):
        return ThermalDecision("pause", f"termika {status.name}: pauza wszystkiego", 0)
    if status == ThermalStatus.CRITICAL:
        if workload == Workload.LIGHT:
            return ThermalDecision("degrade", "termika CRITICAL: tylko lekkie UI", 1)
        return ThermalDecision("pause", "termika CRITICAL: pauza ciezkiej pracy", 0)
    if status == ThermalStatus.SEVERE:
        if workload == Workload.HEAVY:
            return ThermalDecision("pause", "termika SEVERE: pauza inferencji/eksportu", 0)
        return ThermalDecision("degrade", "termika SEVERE: ogranicz watki", 2)
    if status == ThermalStatus.MODERATE:
        if workload == Workload.HEAVY:
            return ThermalDecision("degrade", "termika MODERATE: inferencja ograniczona", 2)
        return ThermalDecision("allow", "termika MODERATE: praca lekka/srednia ok", 4)
    return ThermalDecision("allow", f"termika {status.name}: bez ograniczen", 8)


def measure(fn, repeat=3):
    """Pomiar czasu (min z powtorzen) i szczytu pamieci operacji."""
    best = None
    tracemalloc.start()
    try:
        for _ in range(max(1, repeat)):
            t0 = time.perf_counter()
            fn()
            dt = (time.perf_counter() - t0) * 1000.0
            best = dt if best is None else min(best, dt)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    return {"time_ms": round(best, 3), "memory_mb": round(peak / 1048576, 3)}


def _smoke_ops():
    """Operacje lokalne chatcore do benchmarku smoke (offline)."""
    from .rag import RagIndex
    idx = RagIndex()
    for i in range(50):
        idx.add_document(f"doc{i}", f"dokument {i} o fotografii i grach dla par")
    payload = {"sceny": [{"id": f"s{i}", "tekst": "x" * 200} for i in range(50)]}
    return {
        "rag": ("rag", lambda: idx.search("fotografia gry", limit=5)),
        "czat": ("czat", lambda: hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()).hexdigest()),
        "integracja": ("integracja", lambda: json.loads(json.dumps(payload))),
    }


def benchmark_smoke(ops=None):
    """Benchmark smoke: pomiar + werdykt wzgledem budzetow modulow."""
    report = {}
    for name, (module, fn) in (ops or _smoke_ops()).items():
        m = measure(fn)
        violations = check_budget(module, m["time_ms"], m["memory_mb"])
        report[name] = {**m, "module": module,
                        "ok": not violations, "violations": violations}
    return report


def performance_report():
    """Raport do STATUS: budzety, termika, wynik benchmarku smoke."""
    bench = benchmark_smoke()
    return {
        "budgets": {k: vars(v) for k, v in sorted(BUDGETS.items())},
        "total_size_budget_mb": TOTAL_SIZE_BUDGET_MB,
        "benchmark_smoke": bench,
        "benchmark_ok": all(r["ok"] for r in bench.values()),
        "thermal_policy": {
            s.name: {w.value: thermal_decision(s, w).action for w in Workload}
            for s in ThermalStatus},
    }
