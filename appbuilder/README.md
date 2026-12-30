# App Builder — budowanie aplikacji analogicznie do Game Buildera

Decyzja Andrzeja (30.12.2026): oprócz Game Buildera ma być jeszcze
**App Builder**, a integracja obejmuje wszystkie wymienione repozytoria
(mapa: `docs/INTEGRACJA-WSZYSTKICH.md`, dane: `docs/integracja-wszystkich.json`).

Jeden otwarty format projektu — **JSON IR aplikacji 1.0**
(`schema/app-ir.schema.json`): ekrany, nawigacja, formularze, modele
danych, uprawnienia, assety, AI policy, provenance. Kreator i agenci
edytują JSON IR; eksporter tłumaczy go na szkielet Kotlin/Compose.

## Moduły (kod własny, czysty Python stdlib, 0 zł)

- `validator.py` — struktura, unikalne id, osiągalność ekranów,
  martwe akcje, formularze (pola wymagane z walidacją, akcja submit),
  **uprawnienia minimalne** (każde uzasadnione komponentem/akcją,
  niebezpieczne wymagają rationale), **AI policy** (oznaczenie +
  zgłaszanie treści AI, provenance assetów AI).
- `wizard.py` — Kreator Aplikacji: archetypy `lista-detail`,
  `formularz`, `dashboard`, `czat`, `sklep`, `galeria-foto`;
  każdy generuje JSON IR przechodzący walidator (placeholder-first).
- `export_kotlin.py` — JSON IR → szkielet Kotlin/Compose
  (`MainActivity.kt` z nawigacją, `Models.kt`, `AndroidManifest.xml`
  tylko z uprawnieniami z IR).
- `package.py` — paczka offline **`.oxa`** (odpowiednik `.oxg`
  Game Buildera): deterministyczny ZIP, manifest SHA-256, bramka
  wydania fail-closed (walidator + licencje assetów; copyleft
  blokuje — zastępujemy własną wersją).
- `examples/kreator-<archetyp>.json` — przykładowe projekty Kreatora.
- Ekran App Buildera w szkielecie Android:
  `gamebuilder/android/.../MainActivity.kt` (karta App Builder).

## Użycie

```bash
python3 wizard.py sklep "Moj sklep" > sklep.json
python3 validator.py sklep.json
python3 export_kotlin.py sklep.json eksport/
python3 package.py pack sklep.json sklep.oxa
python3 package.py verify sklep.oxa
python3 -m unittest discover -s tests
```

## Zasady licencyjne

Jak w całym Chat+: nic nie kopiowane bez zweryfikowanej licencji;
GPL/copyleft tylko za zaporą IPC/MCP albo własny zamiennik; oryginały
repozytoriów bez zmian. Komponenty z rejestru przypisane do App
Buildera: `docs/INTEGRACJA-WSZYSTKICH.md`.
