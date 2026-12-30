# Integracja wszystkich repozytoriów — podsumowanie (235/235)

Rejestr `docs/COMPONENTS.md` (235 pozycji z 774 przeanalizowanych repozytoriów
mojealterego) wdrożony falami na main. Każda pozycja ma intake licencji,
decyzję, moduł docelowy, kontrakt i następny krok; pokrycie weryfikują
testy fal (`chatcore/tests/test_fala2.py`, `test_fala3.py`, `test_fala4.py`).

## Fale

| Fala | Pozycji | Zakres | Dokument |
|---|---|---|---|
| 1 | 30 | prio 5–4, rdzeń czatu/LLM | `docs/FALA-1-INTEGRACJA.md` |
| 2 | 79 | prio 4 | `docs/FALA-2-INTEGRACJA.md` |
| 3 | 95 | prio 3 | `docs/FALA-3-INTEGRACJA.md` |
| 4 | 31 | prio ≤2, w tym odrzucenia licencyjne | `docs/FALA-4-INTEGRACJA.md` |
| **Razem** | **235/235** | | `docs/integracja-wszystkich.json` |

## Decyzje licencyjne

- referencja projektowa (wzorzec, bez kopiowania kodu): 110
- własny zamiennik zgodny z projektem: 62
- włączyć z atrybucją po przypięciu wersji: 37
- zapora IPC/MCP albo własny zamiennik (copyleft — nie kopiować): 17
- odrzucić / nie kopiować (licencja lub brak związku): 7
- własny zamiennik do czasu weryfikacji LICENSE: 1
- referencja projektowa; treści tylko z atrybucją CC-BY: 1

Zasada stała: komponent niezgodny licencyjnie zastępujemy własną wersją
zgodną z projektem; copyleft (GPL/AGPL/LGPL) tylko za zaporą IPC/MCP albo
własny zamiennik; brak LICENSE = nie kopiować; MIT/Apache/BSD/CC0 włączamy
z atrybucją po przypięciu wersji i NOTICE. Oryginalne repozytoria bez zmian,
sekrety nigdy nie kopiowane (same nazwy plików).

## Moduły

- agenci/pamięć: 53 pozycji
- rdzeń czatu/LLM: 33 pozycji
- MCP: 31 pozycji
- głos: 27 pozycji
- ikony/dokumentacja: 27 pozycji
- modele/RAG: 26 pozycji
- foto: 14 pozycji
- App Builder: 13 pozycji
- Game Builder: 7 pozycji
- wideo: 4 pozycji

Kod własny na main: `chatcore/` (kontrakty czatu, katalog modeli, manager,
MCP, RAG/pamięć, głos, foto/EXIF, wideo/EDL, rejestr assetów z bramką
licencji), `gamebuilder/` (JSON IR, walidator QD, agenci, Kreator, eksporter
Godot, podgląd, `.oxg`, audio) oraz `appbuilder/` (App IR, walidator,
Kreator, eksporter Kotlin/Compose, paczka `.abx`).

## Co działa

- Kontrakty i implementacje własne modułów powyżej, z testami lokalnymi
  (m.in. pokrycie fal 235/235, walidatory JSON IR/App IR, bramki wydania).
- Szkielet Android Game Buildera zbudowany lokalnie (BUILD SUCCESSFUL,
  bramka 16 KB); przebudowa po nowszych ekranach czeka na środowisko.

## Co czeka

- **Intake wag/wersji**: przypięcie wersji i NOTICE przy włączaniu pozycji
  MIT/Apache; wybór wag GGUF i wbudowanie llama.cpp JNI/NDK (inferencja
  na telefonie), TTS po intake licencji.
- **Urządzenie**: test APK na telefonie, eksport Godot Android/Web,
  TalkBack, termika/ADPF.
- **Decyzje Andrzeja**: LICENSE własnego kodu Chat+ (proponowane MIT),
  konta/klucze zewnętrzne, jeśli mają wejść adaptery BYOK/BYOL.
