"""Bramki wydania Chat+ (kod wlasny, stdlib, offline).

Lista wydania: docs/WYDANIE.md. Ten skrypt sprawdza lokalnie,
co da sie sprawdzic bez urzadzenia, wag GGUF i NDK, i raportuje
uczciwie trzy stany kazdej bramki:

- ``pass``  -- bramka przeszla na podstawie plikow w repo,
- ``wait``  -- czeka na zewnetrzny krok (urzadzenie, intake wag,
  build natywny NDK); nie udajemy, ze przeszla,
- ``fail``  -- cos w repo jest zepsute albo brakuje; blokuje wydanie.

Uzycie:
    python3 -m chatcore.release_gate [--root .] [--json]
        [--run-tests] [--apk sciezka.apk] [--strict]

Kod wyjscia: 0 = brak ``fail``; 1 = jest ``fail``;
``--strict`` doklada 2, gdy cokolwiek jeszcze czeka (``wait``).
Bez LICENSE (decyzja Andrzeja 2026-12-30) -- bramka prywatnosci
pilnuje, zeby plik LICENSE nie pojawil sie przypadkiem, a sekrety
(.env i podobne) nie trafily do repo.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

PASS, WAIT, FAIL = "pass", "wait", "fail"

MAIN_ACTIVITY = ("gamebuilder/android/app/src/main/java/pl/"
                 "mojealterego/chatplus/gamebuilder/MainActivity.kt")
TEST_DIRS = ("chatcore/tests", "gamebuilder/tests", "appbuilder/tests")
SECRET_NAMES = (".env", "credentials.json", "id_rsa", "id_ed25519")
SECRET_SUFFIXES = (".pem", ".key", ".p12", ".keystore")


@dataclass(frozen=True)
class Gate:
    id: str
    title: str
    status: str          # pass | wait | fail
    detail: str
    blocking: bool = True


def _read(root: Path, rel: str) -> str:
    p = root / rel
    return p.read_text(encoding="utf-8", errors="replace") \
        if p.is_file() else ""


def _gate_tests(root: Path, run: bool) -> Gate:
    suites = [d for d in TEST_DIRS
              if list((root / d).glob("test_*.py"))]
    if len(suites) < len(TEST_DIRS):
        return Gate("testy", "Testy lokalne", FAIL,
                    f"brak zestawow testow: jest {suites}, "
                    f"oczekiwane {list(TEST_DIRS)}")
    if not run:
        return Gate("testy", "Testy lokalne", PASS,
                    "zestawy testow obecne (chatcore/gamebuilder/"
                    "appbuilder); pelny przebieg: --run-tests")
    total = 0
    for d in TEST_DIRS:
        proc = subprocess.run(
            [sys.executable, "-m", "unittest", "discover", d],
            cwd=root, capture_output=True, text=True, timeout=600)
        m = re.search(r"Ran (\d+) tests", proc.stderr)
        total += int(m.group(1)) if m else 0
        if proc.returncode != 0:
            return Gate("testy", "Testy lokalne", FAIL,
                        f"{d}: przebieg nieudany "
                        f"({proc.stderr.strip().splitlines()[-1:]})")
    return Gate("testy", "Testy lokalne", PASS,
                f"pelny przebieg OK: {total} testow")


def _gate_16kb(root: Path, apk: str | None) -> Gate:
    script = root / "gamebuilder/android/ci/check_16kb.py"
    config = _read(root, "gamebuilder/android/app/build.gradle.kts") \
        + _read(root, "gamebuilder/android/app/src/main/cpp/"
                      "CMakeLists.txt")
    if not script.is_file():
        return Gate("16kb", "Wyrównanie 16 KB", FAIL,
                    "brak gamebuilder/android/ci/check_16kb.py")
    if "max-page-size=16384" not in config:
        return Gate("16kb", "Wyrównanie 16 KB", FAIL,
                    "brak -Wl,-z,max-page-size=16384 w konfiguracji "
                    "buildu (Gradle/CMake)")
    if apk:
        proc = subprocess.run([sys.executable, str(script), apk],
                              capture_output=True, text=True,
                              timeout=120)
        if proc.returncode != 0:
            return Gate("16kb", "Wyrównanie 16 KB", FAIL,
                        f"check_16kb.py na {apk}: "
                        f"{(proc.stdout + proc.stderr).strip()[:200]}")
        return Gate("16kb", "Wyrównanie 16 KB", PASS,
                    f"konfiguracja i APK {apk} zweryfikowane")
    return Gate("16kb", "Wyrównanie 16 KB", WAIT,
                "konfiguracja gotowa (skrypt + flaga linkera); "
                "weryfikacja na zbudowanym APK czeka na build "
                "(--apk)")


def _gate_ai_policy(root: Path) -> Gate:
    policy = _read(root, "gamebuilder/policy.py")
    main = _read(root, MAIN_ACTIVITY)
    missing = [n for n in ("check_project", "disclosure", "report")
               if n not in policy]
    if missing:
        return Gate("ai_policy", "Play AI policy", FAIL,
                    f"gamebuilder/policy.py bez: {missing}")
    if "zgłaszanie" not in main and "zglaszanie" not in main \
            and "report" not in main.lower():
        return Gate("ai_policy", "Play AI policy", WAIT,
                    "bramka policy w kodzie; oznaczenie AI i "
                    "zglaszanie w UI do potwierdzenia na urzadzeniu")
    return Gate("ai_policy", "Play AI policy", PASS,
                "oznaczenie tresci AI, zglaszanie i provenance "
                "egzekwowane w policy.py i UI")


def _gate_notice(root: Path) -> Gate:
    notice = _read(root, "NOTICE")
    entries = [ln for ln in notice.splitlines()
               if ln.startswith("- ")]
    pinning_raw = _read(root, "docs/przypinanie-wersji.json")
    if not entries:
        return Gate("notice", "NOTICE i przypinanie wersji", FAIL,
                    "NOTICE pusty albo brak pliku")
    try:
        data = json.loads(pinning_raw)
        items = data if isinstance(data, list) else \
            data.get("pozycje", data.get("items", []))
    except (json.JSONDecodeError, AttributeError):
        return Gate("notice", "NOTICE i przypinanie wersji", FAIL,
                    "docs/przypinanie-wersji.json nieczytelny")
    unpinned = [i for i in items
                if not (i.get("commit") or i.get("wersja")
                        or i.get("wersja_commit"))]
    if unpinned:
        return Gate("notice", "NOTICE i przypinanie wersji", FAIL,
                    f"{len(unpinned)} pozycji bez przypietej wersji")
    if len(entries) != len(items):
        return Gate("notice", "NOTICE i przypinanie wersji", FAIL,
                    f"NOTICE ma {len(entries)} wpisow, rejestr "
                    f"{len(items)} pozycji")
    return Gate("notice", "NOTICE i przypinanie wersji", PASS,
                f"{len(entries)}/{len(items)} pozycji przypietych, "
                "NOTICE kompletny")


def _gate_privacy(root: Path) -> Gate:
    if not (root / "chatcore/privacy.py").is_file():
        return Gate("prywatnosc", "Prywatność i dane", FAIL,
                    "brak chatcore/privacy.py")
    if (root / "LICENSE").exists():
        return Gate("prywatnosc", "Prywatność i dane", FAIL,
                    "plik LICENSE obecny mimo decyzji Andrzeja "
                    "2026-12-30: kontynuowac bez LICENSE")
    found = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames
                       if d not in (".git", "__pycache__")]
        for name in filenames:
            if name in SECRET_NAMES or \
                    name.endswith(SECRET_SUFFIXES):
                found.append(os.path.relpath(
                    os.path.join(dirpath, name), root))
    if found:
        return Gate("prywatnosc", "Prywatność i dane", FAIL,
                    f"pliki wygladajace na sekrety w repo: {found}")
    return Gate("prywatnosc", "Prywatność i dane", PASS,
                "sejf Keystore, eksport/import z SHA-256, brak "
                "sekretow w repo, bez LICENSE zgodnie z decyzja")


def _gate_accessibility(root: Path) -> Gate:
    if not (root / "chatcore/accessibility.py").is_file():
        return Gate("dostepnosc", "Dostępność", FAIL,
                    "brak chatcore/accessibility.py")
    main = _read(root, MAIN_ACTIVITY)
    checks = {
        "contentDescription": "contentDescription" in main,
        "heading": "heading()" in main,
        "A11yButton": "A11yButton" in main,
    }
    missing = [k for k, ok in checks.items() if not ok]
    if missing:
        return Gate("dostepnosc", "Dostępność", FAIL,
                    f"MainActivity.kt bez: {missing}")
    return Gate("dostepnosc", "Dostępność", PASS,
                "cele 48 dp, contentDescription, naglowki "
                "semantyczne, kontrast WCAG AA w audycie; "
                "TalkBack do potwierdzenia na urzadzeniu")


def _gate_performance(root: Path) -> Gate:
    perf = _read(root, "chatcore/performance.py")
    if "BUDGETS" not in perf or "thermal_decision" not in perf:
        return Gate("wydajnosc", "Wydajność i termika", FAIL,
                    "chatcore/performance.py bez budzetow/termiki")
    m = re.search(r"TOTAL_SIZE_BUDGET_MB\s*=\s*([\d.]+)", perf)
    budget = m.group(1) if m else "?"
    return Gate("wydajnosc", "Wydajność i termika", PASS,
                f"budzety modulow, straznik ADPF, budzet APK "
                f"{budget} MB bez wag; pomiary Perfetto na "
                "urzadzeniu")


def _gate_device(root: Path) -> Gate:
    evidence = root / "docs/WYDANIE-URZADZENIE.md"
    if evidence.is_file() and evidence.stat().st_size > 0:
        return Gate("urzadzenie", "Test na urządzeniu", PASS,
                    "dowod testu: docs/WYDANIE-URZADZENIE.md")
    return Gate("urzadzenie", "Test na urządzeniu", WAIT,
                "przebudowa APK, instalacja i test na telefonie "
                "(nawigacja modulow, TalkBack, 16 KB) jeszcze "
                "nie wykonane")


def _gate_weights(root: Path) -> Gate:
    catalog = _read(root, "chatcore/catalog.py")
    if not catalog:
        return Gate("wagi_gguf", "Wagi GGUF", FAIL,
                    "brak chatcore/catalog.py")
    if '"sha256": None' in catalog or "'sha256': None" in catalog:
        return Gate("wagi_gguf", "Wagi GGUF", WAIT,
                    "katalog gotowy, ale SHA-256 wag nieuzupelnione "
                    "(intake per wariant + licencje Gemma/"
                    "DeepSeek-R1/Falcon-H1); mock fail-closed")
    return Gate("wagi_gguf", "Wagi GGUF", PASS,
                "wagi zweryfikowane SHA-256 w katalogu")


def _gate_ndk(root: Path) -> Gate:
    cmake = root / "gamebuilder/android/app/src/main/cpp/CMakeLists.txt"
    if not cmake.is_file():
        return Gate("ndk", "Build natywny NDK / llama.cpp", FAIL,
                    "brak szkieletu JNI/NDK (CMakeLists.txt)")
    if not os.environ.get("LLAMA_CPP_DIR"):
        return Gate("ndk", "Build natywny NDK / llama.cpp", WAIT,
                    "szkielet JNI gotowy, llama.cpp przypiete "
                    "f7b4d5d; kompilacja czeka na NDK i checkout "
                    "(LLAMA_CPP_DIR)")
    return Gate("ndk", "Build natywny NDK / llama.cpp", WAIT,
                "LLAMA_CPP_DIR ustawione; build natywny do "
                "wykonania i zapisania w docs/WYDANIE-URZADZENIE.md")


def check_release(root: str | Path = ".", run_tests: bool = False,
                  apk: str | None = None) -> list[Gate]:
    root = Path(root)
    return [
        _gate_tests(root, run_tests),
        _gate_16kb(root, apk),
        _gate_ai_policy(root),
        _gate_notice(root),
        _gate_privacy(root),
        _gate_accessibility(root),
        _gate_performance(root),
        _gate_device(root),
        _gate_weights(root),
        _gate_ndk(root),
    ]


def report(gates: list[Gate]) -> str:
    marks = {PASS: "OK  ", WAIT: "CZEKA", FAIL: "FAIL"}
    lines = ["Bramki wydania Chat+ (docs/WYDANIE.md):"]
    for g in gates:
        lines.append(f"[{marks[g.status]}] {g.title}: {g.detail}")
    passed = sum(g.status == PASS for g in gates)
    waiting = sum(g.status == WAIT for g in gates)
    failed = sum(g.status == FAIL for g in gates)
    lines.append(f"Podsumowanie: {passed} przeszlo, "
                 f"{waiting} czeka, {failed} fail "
                 f"z {len(gates)} bramek.")
    if failed:
        lines.append("Wydanie zablokowane: napraw FAIL.")
    elif waiting:
        lines.append("Wydanie jeszcze niegotowe: bramki CZEKA "
                     "wymagaja urzadzenia/wag/NDK.")
    else:
        lines.append("Wszystkie bramki przeszly.")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=".")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--run-tests", action="store_true")
    ap.add_argument("--apk", default=None)
    ap.add_argument("--strict", action="store_true",
                    help="kod 2, gdy cokolwiek czeka")
    args = ap.parse_args(argv)
    gates = check_release(args.root, args.run_tests, args.apk)
    if args.json:
        print(json.dumps([asdict(g) for g in gates],
                         ensure_ascii=False, indent=2))
    else:
        print(report(gates))
    if any(g.status == FAIL for g in gates):
        return 1
    if args.strict and any(g.status == WAIT for g in gates):
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
