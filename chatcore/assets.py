"""Rejestr assetów/dokumentacji Chat+ — kod własny (fala 3).

Każdy asset (ikona, czcionka, dokumentacja) wchodzi tylko
z ustaloną licencją. Copyleft/nieznana licencja blokuje dołączenie
do paczki aplikacji; dozwolone jest co najwyżej narzędzie
zewnętrzne za zaporą IPC/MCP albo własny zamiennik.
"""
from __future__ import annotations

from dataclasses import dataclass, field

PERMISSIVE = {"MIT", "APACHE-2.0", "BSD-2-CLAUSE", "BSD-3-CLAUSE",
              "CC0-1.0", "ISC", "OFL-1.1", "UNLICENSE"}
COPYLEFT = {"GPL-2.0", "GPL-3.0", "AGPL-3.0", "LGPL-2.1", "LGPL-3.0",
            "CC-BY-NC-4.0", "CC-BY-SA-4.0", "BSL-1.1", "MPL-2.0"}
ATTRIBUTION = {"CC-BY-4.0", "CC-BY-3.0"}


def classify(license_id: str) -> str:
    lic = (license_id or "").strip().upper()
    if lic in PERMISSIVE:
        return "permissive"
    if lic in ATTRIBUTION:
        return "attribution"
    if lic in COPYLEFT:
        return "copyleft"
    return "unknown"


@dataclass
class AssetEntry:
    name: str
    kind: str               # icon|font|doc|image|audio|other
    license_id: str
    source: str = ""
    version: str = ""
    attribution: str = ""

    @property
    def category(self) -> str:
        return classify(self.license_id)

    @property
    def bundleable(self) -> bool:
        """Czy asset może wejść do paczki aplikacji."""
        if self.category == "permissive":
            return bool(self.version)
        if self.category == "attribution":
            return bool(self.version and self.attribution)
        return False


@dataclass
class AssetRegistry:
    entries: list[AssetEntry] = field(default_factory=list)

    def add(self, entry: AssetEntry) -> AssetEntry:
        if any(e.name == entry.name for e in self.entries):
            raise ValueError(f"duplikat assetu: {entry.name}")
        self.entries.append(entry)
        return entry

    def gate(self) -> list[str]:
        """Bramka wydania: lista blokad (pusta = można pakować)."""
        blocks = []
        for e in self.entries:
            if e.category == "unknown":
                blocks.append(f"{e.name}: licencja nieustalona "
                              f"({e.license_id or 'brak'}) — zweryfikować "
                              "LICENSE albo własny zamiennik")
            elif e.category == "copyleft":
                blocks.append(f"{e.name}: {e.license_id} — nie dołączać; "
                              "zapora IPC/MCP albo własny zamiennik")
            elif not e.version:
                blocks.append(f"{e.name}: brak przypiętej wersji")
            elif e.category == "attribution" and not e.attribution:
                blocks.append(f"{e.name}: brak tekstu atrybucji CC-BY")
        return blocks

    def notice(self) -> str:
        lines = ["NOTICE — assety i dokumentacja Chat+", ""]
        for e in sorted(self.entries, key=lambda x: x.name):
            if not e.bundleable:
                continue
            lines.append(f"- {e.name} {e.version} ({e.license_id})"
                         + (f" — {e.attribution}" if e.attribution else "")
                         + (f" — {e.source}" if e.source else ""))
        return "\n".join(lines) + "\n"
