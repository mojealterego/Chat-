"""Przypinanie wersji i generowanie NOTICE — kod własny.

Źródło: docs/przypinanie-wersji.json (37 pozycji „włączyć
z atrybucją po przypięciu wersji”, fale 1–4). Pozycja bez
przypiętego commita nie wchodzi do paczki (fail-closed) i nie
pojawia się w NOTICE, dopóki intake z repo źródłowego nie
przypisze wersji. NOTICE budowany jest przez rejestr assetów
(chatcore/assets.py, fala 3).
"""
from __future__ import annotations

import json
import pathlib

try:  # import pakietowy i bezpośredni (testy)
    from .assets import AssetEntry, AssetRegistry
except ImportError:  # pragma: no cover
    from assets import AssetEntry, AssetRegistry

# licencje złożone rozkładamy na składowe permissive
COMPOSITE = {"MIT OR Apache-2.0": "MIT"}


def load_pins(path: str | pathlib.Path) -> list[dict]:
    data = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    return data["pozycje"]


def registry_from_pins(pins: list[dict]) -> AssetRegistry:
    reg = AssetRegistry()
    for p in pins:
        lic = COMPOSITE.get(p["license_id"], p["license_id"])
        reg.add(AssetEntry(
            name=p["repo"], kind="other", license_id=lic,
            source=f"moduł: {p['modul']}; fala {p['fala']}",
            version=p["wersja_commit"],
            attribution=p["atrybucja_notice"]))
    return reg


def gate(pins: list[dict]) -> list[str]:
    """Blokady włączenia: brak przypięcia albo licencja niepermissive."""
    return registry_from_pins(pins).gate()


def notice(pins: list[dict]) -> str:
    """NOTICE tylko z pozycji przypiętych (bundleable)."""
    body = registry_from_pins(pins).notice()
    header = ("NOTICE — komponenty zewnętrzne Chat+ "
              "(przypięte wersje, fale 1–4)\n"
              "Generowane z docs/przypinanie-wersji.json przez "
              "chatcore/pinning.py.\n"
              "Pozycje bez przypiętego commita nie są tu wymienione "
              "i nie wolno ich włączać do czasu intake.\n\n")
    # assets.notice() dokłada własny nagłówek — zastępujemy go
    lines = body.splitlines()
    entries = [ln for ln in lines if ln.startswith("- ")]
    return header + "\n".join(entries) + "\n"


if __name__ == "__main__":  # pragma: no cover
    import sys
    pins = load_pins(sys.argv[1] if len(sys.argv) > 1
                     else "docs/przypinanie-wersji.json")
    print(notice(pins), end="")
    blocks = gate(pins)
    if blocks:
        print(f"\nBramka: {len(blocks)} blokad (pozycje do intake):",
              file=sys.stderr)
        for b in blocks:
            print(f"  {b}", file=sys.stderr)
