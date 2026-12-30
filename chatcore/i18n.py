"""Katalog tekstow PL/EN Chat+ (kod wlasny, stdlib).

Jeden katalog dla wszystkich modulow: etykiety nawigacji, akcje
wspolne, ekran Ustawienia i opisy dostepnosci (contentDescription
dla TalkBack). Zasady:
- PL jest jezykiem zrodlowym i fallbackiem; brak klucza w EN
  zwraca tekst PL, brak w PL podnosi KeyError (blad programisty,
  nie uzytkownika).
- Placeholdery w formacie {nazwa}; spojnosc placeholderow miedzy
  PL i EN sprawdza validate_catalog() i testy.
- Klucze: modul.<id>, akcja.<id>, ustawienia.<id>, a11y.<id>,
  naglowek.<id>, karta.<modul>.<id> (karty modulow Androida;
  wartosci wielolinijkowe: pierwsza linia = nazwa grupy,
  kolejne = pozycje listy). Katalog Kotlin w MainActivity.kt
  (obiekt Strings) jest generowany z tego pliku i pilnowany
  testami zgodnosci.
"""

from __future__ import annotations

import re

LANGUAGES = ("pl", "en")
DEFAULT_LANGUAGE = "pl"

STRINGS: dict[str, dict[str, str]] = {
    "pl": {
        "naglowek.podtytul": "Jedna aplikacja: czat lokalny, Game Builder, App Builder, foto, wideo, glos, modele i integracja 235 repozytoriow. Koszt 0 zl, offline-first.",
        "modul.czat": "Czat",
        "modul.agenci": "Agenci",
        "modul.przegladarka": "Przegladarka",
        "modul.workflow": "Workflow",
        "modul.game": "Game Builder",
        "modul.app": "App Builder",
        "modul.foto": "Foto",
        "modul.wideo": "Wideo",
        "modul.glos": "Glos",
        "modul.modele": "Modele",
        "modul.integracja": "Integracja 235",
        "modul.prywatnosc": "Prywatnosc",
        "modul.ustawienia": "Ustawienia",
        "akcja.wyslij": "Wyslij",
        "akcja.dalej": "Dalej",
        "akcja.od_nowa": "Od nowa",
        "akcja.zglos": "Zglos nieodpowiednia tresc",
        "akcja.zapisano": "Zapisano ustawienia.",
        "ustawienia.tytul": "Ustawienia",
        "ustawienia.jezyk": "Jezyk interfejsu",
        "ustawienia.jezyk_pl": "Polski",
        "ustawienia.jezyk_en": "English",
        "ustawienia.rozmiar_tekstu": "Rozmiar tekstu: {procent}%",
        "ustawienia.tryb_ciemny": "Tryb ciemny",
        "ustawienia.tryb_systemowy": "Systemowy",
        "ustawienia.tryb_jasny": "Jasny",
        "ustawienia.tryb_ciemny_opcja": "Ciemny",
        "ustawienia.opis": "Ustawienia dzialaja od razu i sa zapisywane lokalnie (kategoria ustawienia w eksporcie danych). Rozmiar tekstu doklada sie do ustawien systemowych Androida.",
        "a11y.modul": "Modul {nazwa}",
        "a11y.modul_wybrany": "Modul {nazwa}, wybrany",
        "a11y.zmniejsz": "Zmniejsz: {nazwa}",
        "a11y.zwieksz": "Zwieksz: {nazwa}",
        "a11y.wybor": "{nazwa}: {opcja}",
        "a11y.wybor_wybrany": "{nazwa}: {opcja}, wybrana opcja",
        "a11y.wiadomosc": "Pole wiadomosci do czatu lokalnego",
        "a11y.limit_krokow": "Limit krokow",
        "a11y.retry": "Retry wezla",
        "a11y.rozmiar_tekstu": "Rozmiar tekstu",
        "modul.wydajnosc": "Wydajnosc",
        "modul.wydanie": "Wydanie",
        "karta.wspolne.limit_krokow": "  Limit krokow: {liczba}  ",
        "karta.wspolne.retry": "  Retry wezla: {liczba}  ",
        "karta.wydajnosc.tytul": "Wydajnosc i termika",
        "karta.wydajnosc.intro": "Budzety modulow i straznik termiczny ADPF (model: chatcore/performance.py). Pomiary urzadzenia: Perfetto i PowerManager thermal headroom na telefonie.",
        "karta.wydajnosc.grupa_budzety": "Budzety\nCzat: 50 ms / 64 MB, RAG: 100 ms / 128 MB\nGame/App Builder: 500 ms / 256 MB\nFoto: 1000 ms / 384 MB, Wideo: 2000 ms / 512 MB\nGlos: 300 ms / 192 MB, Modele: 100 ms / 1024 MB\nAPK bez wag: budzet rozmiaru 150 MB",
        "karta.wydajnosc.grupa_termika": "Termika ADPF\nNONE/LIGHT: bez ograniczen, do 8 watkow\nMODERATE: inferencja degraduje do 2 watkow\nSEVERE: pauza inferencji i eksportu\nCRITICAL: tylko lekkie UI, EMERGENCY: pauza wszystkiego\nThermal headroom >= 1.0 traktowany jak SEVERE",
        "karta.wydajnosc.grupa_benchmark": "Benchmark\nSmoke lokalny: RAG, czat, integracja w budzetach\nPomiar czasu i szczytu pamieci operacji chatcore\nNaruszenie budzetu raportowane, nie ukrywane",
        "karta.wydanie.tytul": "Wydanie - bramki przed publikacja",
        "karta.wydanie.intro": "Lista wydania: docs/WYDANIE.md; sprawdzenie lokalne: python3 -m chatcore.release_gate --run-tests. Bez LICENSE (decyzja 2026-12-30).",
        "karta.wydanie.grupa_przeszlo": "Przeszlo\nTesty lokalne wszystkich modulow\nPlay AI policy: oznaczenie AI, zglaszanie, provenance\nNOTICE: 37/37 pozycji przypietych wersja\nPrywatnosc: Keystore, eksport SHA-256, brak sekretow\nDostepnosc: 48 dp, contentDescription, kontrast AA\nWydajnosc: budzety modulow, termika ADPF, APK 150 MB",
        "karta.wydanie.grupa_czeka": "Czeka\n16 KB: weryfikacja check_16kb.py na zbudowanym APK\nUrzadzenie: przebudowa APK, telefon, TalkBack\nWagi GGUF: intake SHA-256 i licencji, Granite ready\nNDK: build natywny llama.cpp f7b4d5d, inferencja",
        "karta.wydanie.grupa_przed": "Przed publikacja\nrelease_gate --strict ma dac kod 0\nRelease z R8 i wlasnym kluczem podpisywania\nGoogle Play: osobna decyzja, Data safety, AI disclosure",
        "karta.prywatnosc.tytul": "Prywatnosc - bezpieczenstwo i dane",
        "karta.prywatnosc.intro": "Kod wlasny chatcore/privacy.py; sekrety tylko w Android Keystore, nigdy w repo, eksportach ani logach.",
        "karta.prywatnosc.grupa_sejf": "Sejf\nKontrakt SecretVault: put/get/delete, lista tylko nazw\nAndroid: klucz AES-GCM w Keystore, szyfrogram lokalnie\nEksport odrzuca klucze wygladajace na sekrety (fail-closed)",
        "karta.prywatnosc.grupa_dane": "Dane\nEksport JSON z SHA-256, import weryfikuje hash i schemat\nKategorie: profil, czaty, projekty gry/aplikacji, ustawienia, pamiec\nUsuwanie kategorii lub calosci po jawnym potwierdzeniu USUN",
        "karta.prywatnosc.grupa_audyt": "Audyt i kopia\nDziennik audytu append-only z lancuchem hashy\nKopia projektow Game/App Buildera: manifest SHA-256\nOdtwarzanie kopii fail-closed po weryfikacji",
        "karta.foto.tytul": "Foto - potok edycji (14 repozytoriow w rejestrze)",
        "karta.foto.intro": "Operacje niedestrukcyjne, presety, eksport bez GPS, kolejka wsadowa (chatcore/photo_pipeline.py). GIMP 3 + darktable GPL za zapora IPC/MCP.",
        "karta.foto.grupa_presety": "Presety\nportret: balans bieli 5500K, ekspozycja +0.3 EV, odszumianie, wyostrzanie\nkrajobraz: ekspozycja -0.2 EV, mocne wyostrzanie\nnoc: ekspozycja +1.0 EV, odszumianie 0.8, 3800K\nczarno-biale i miniaturka 800x800",
        "karta.foto.grupa_operacje": "Operacje\ncrop / resize / rotate 90-180-270\nexposure EV -5..5, white_balance 2000..12000K\ndenoise 0..1, sharpen 0..3 - zakresy walidowane\noryginal nigdy nie jest nadpisywany",
        "karta.foto.grupa_eksport": "Eksport\njpeg / png / webp / tiff, plan z sidecar JSON\nGPS usuwany z EXIF domyslnie (prywatnosc)\nkolejka: wiele zrodel x preset, deduplikacja, ponowienia",
        "karta.wideo.tytul": "Wideo - potok montazu (4 repozytoria w rejestrze)",
        "karta.wideo.intro": "Os czasu, napisy, eksport EDL/JSON/SRT (chatcore/video_pipeline.py). Shotcut / Kdenlive GPL za zapora IPC/MCP.",
        "karta.wideo.grupa_os": "Os czasu\ndopisywanie ujec ripple - bez luk na sciezce\nprzycinanie glowy/ogona z przesunieciem reszty\nusuwanie ujecia z domknieciem luki, podzial ujecia\nwalidacja nakladek i czasow na kazdej sciezce",
        "karta.wideo.grupa_napisy": "Napisy\nSRT import/eksport, walidacja czytelnosci\nmaks. 21 znakow/s, min. 0.8 s, bez nachodzenia\nnapis poza koncem osi czasu blokuje eksport",
        "karta.wideo.grupa_eksport": "Eksport\npakiet EDL + JSON + SRT dla adaptera studia\nJSON osi czasu w obie strony (roundtrip)\neksport fail-closed przy bledach walidacji",
        "karta.glos.tytul": "Glos - potok STT/TTS (27 repozytoriow w rejestrze)",
        "karta.glos.intro": "Kolejka STT/TTS, normalizacja PL, zgody fail-closed (chatcore/voice_pipeline.py). TTS po intake licencji (Kokoro/Chatterbox), Piper jako proces zewnetrzny.",
        "karta.glos.grupa_tts": "TTS\nnormalizacja PL: liczby, godziny, kwoty slownie\ndzielenie na fragmenty, szacowany czas, manifest SHA-256\nklon glosu tylko z wazna zgoda - bez zgody zadanie nie powstaje",
        "karta.glos.grupa_stt": "STT\nwalidacja WAV przed kolejkowaniem\nmock offline nie udaje rozpoznawania mowy\nwhisper.cpp po intake licencji i wag",
        "karta.glos.grupa_kolejka": "Kolejka\ndeduplikacja zadan po hashu tresci\nmanifest wynikow JSON z hashami plikow\nbledy silnika raportowane, nie ukrywane",
        "karta.modele.tytul": "Modele GGUF (26 repozytoriow modele/RAG)",
        "karta.modele.linie": "Katalog: Granite 4.0 (Apache-2.0), Gemma (Gemma Terms), DeepSeek-R1 distill (warunkowo), Falcon-H1 (warunkowo)\nMenedzer: pobieranie wznawialne, SHA-256 fail-closed, token w Keystore\nSilnik llama.cpp przypiety f7b4d5d; szkielet JNI/NDK gotowy\nCzeka: intake wag (SHA-256 per wariant) i build natywny na urzadzeniu",
        "karta.integracja.tytul": "Integracja 235 repozytoriow",
        "karta.integracja.linie": "Pokrycie 235/235: fala 1 = 30, fala 2 = 79, fala 3 = 95, fala 4 = 31\nDecyzje: referencja 110, wlasny zamiennik 63, z atrybucja 37, zapora copyleft 17, odrzucenia 7\n37/37 pozycji z atrybucja przypietych wersja, NOTICE kompletny\nSzczegoly: docs/INTEGRACJA-WSZYSTKICH.md i docs/STATUS.md",
        "karta.game.tytul": "Chat+ Game Builder",
        "karta.game.podtytul": "Projekty (JSON IR v1.0) — koszt 0 zl, placeholder-first",
        "karta.game.podglad_ir": "Podglad JSON IR",
        "karta.agenci_runtime.tytul": "Agenci — runtime wlasny",
        "karta.agenci_runtime.linie": "Petla narzedzi: planner -> narzedzie -> wynik -> final\nRole gry: rezyser, mechanika, narracja, QA\nRole aplikacji: produkt, UX, dane, QA\nPamiec sesji: wiadomosci, fakty, wyniki narzedzi",
        "karta.agenci_runtime.prog": "confirmOverUsd (prog potwierdzenia kosztu)",
        "karta.agenci_runtime.stopka": "Narzedzia lokalne kosztuja 0 zl; platne adaptery BYOK powyzej progu wymagaja potwierdzenia (fail-closed).",
        "karta.przegladarka.tytul": "Przegladarka — agent wlasny",
        "karta.przegladarka.linie": "Plan krokow: goto -> click -> type -> extract\nMock strony offline; prawdziwa przegladarka po tescie urzadzenia",
        "karta.przegladarka.zgoda_tak": "Zgoda na platne/wysylke: TAK",
        "karta.przegladarka.zgoda_nie": "Zgoda na platne/wysylke: NIE (fail-closed)",
        "karta.przegladarka.stopka": "pay/submit/send bez zgody czlowieka nie sa wykonywane; domena poza allowlista blokuje plan.",
        "karta.workflow.tytul": "Workflow — silnik wlasny",
        "karta.workflow.linie": "Graf wezlow: task -> condition -> task\nWarunki: porownania i and/or/not na zmiennych, bez eval\nDziennik: kazdy wezel i kazda proba z wynikiem/bledem",
        "karta.workflow.stopka": "Brak handlera albo petla w grafie = fail-closed z wpisem w dzienniku.",
        "karta.agenci_llm.tytul": "Agenci (lokalny LLM)",
        "karta.agenci_llm.petla": "Petla: prompt -> model -> walidator JSON IR -> poprawka",
        "karta.agenci_llm.role": "Rezyser / GDD — szkielet gry z briefu\nMechanika — wezly logiki i zmienne\nNarracja — graf dialogow bez slepych uliczek\nQA / walidator — poprawki wg bledow walidatora",
        "karta.agenci_llm.stopka": "Silnik: mock deterministyczny (offline, 0 zl). Docelowo llama.cpp GGUF po weryfikacji SHA-256 modelu.",
        "karta.kreator.tytul": "Kreator Gier",
        "karta.kreator.podtytul": "Archetyp + styl + tier -> JSON IR (placeholder-first, 0 zl)",
        "karta.kreator.archetyp": "Archetyp",
        "karta.kreator.styl": "Styl",
        "karta.kreator.tier": "Tier",
        "karta.kreator.sceny_runner": "menu, bieg, 2 zakonczenia",
        "karta.kreator.sceny_platformer": "menu, poziom1, most (QTE fail-forward), brzeg, 2 zakonczenia",
        "karta.kreator.sceny_puzzle": "menu, plansza, podpowiedz, zakonczenie",
        "karta.kreator.sceny_narrative": "menu, 2 rozdzialy (DAG, wybor niewidoczny), QTE fail-forward, 3 zakonczenia",
        "karta.kreator.sceny": "Sceny: {sceny}",
        "karta.kreator.budzet": "Budzet assetow na scene (QD): {mb} MB",
        "karta.kreator.stopka": "GDD: 16 sekcji, szkielet z briefu (draft/todo), zatwierdzenie sekcji to bramka czlowieka.",
        "karta.podglad.tytul": "Podglad gry (Sandbox Preview)",
        "karta.podglad.ai": "Tresc wygenerowana lub wspierana przez AI",
        "karta.podglad.brak_sceny": "Brak sceny {id}",
        "karta.podglad.zmienne": "Zmienne: {wartosci}",
        "karta.podglad.zakonczenie": "Zakonczenie gry.",
        "karta.podglad.qte_sukces": "QTE: sukces",
        "karta.podglad.qte_porazka": "QTE: porazka",
        "karta.podglad.zgloszono": "Zgloszenie przyjete (log audytu, bramka Play AI policy).",
        "karta.appbuilder.tytul": "App Builder",
        "karta.appbuilder.podtytul": "Archetyp -> JSON IR aplikacji -> Kotlin/Compose + paczka .oxa (0 zl)",
        "karta.appbuilder.archetyp": "Archetyp aplikacji",
        "karta.appbuilder.ekrany_lista": "lista, szczegoly, edycja (formularz)",
        "karta.appbuilder.ekrany_formularz": "formularz, dziekujemy",
        "karta.appbuilder.ekrany_dashboard": "dashboard z wykresem, lista, edycja",
        "karta.appbuilder.ekrany_czat": "czat AI (oznaczenie + zglaszanie), ustawienia",
        "karta.appbuilder.ekrany_sklep": "katalog, produkt, koszyk",
        "karta.appbuilder.ekrany_galeria": "galeria, podglad (kamera z uzasadnieniem)",
        "karta.appbuilder.ekrany": "Ekrany: {ekrany}",
        "karta.appbuilder.stopka": "Walidator: osiagalnosc ekranow, martwe akcje, uprawnienia minimalne, AI policy. Mapa integracji 235 repozytoriow w docs/INTEGRACJA-WSZYSTKICH.md.",
        "karta.czat.tytul": "Czat lokalny (Chat+)",
        "karta.czat.silnik": "Silnik: {silnik}; llama.cpp: {stan}",
        "karta.czat.ty": "Ty",
        "karta.czat.wiadomosc": "Wiadomosc",
    },
    "en": {
        "naglowek.podtytul": "One app: local chat, Game Builder, App Builder, photo, video, voice, models and integration of 235 repositories. Cost 0 zl, offline-first.",
        "modul.czat": "Chat",
        "modul.agenci": "Agents",
        "modul.przegladarka": "Browser",
        "modul.workflow": "Workflow",
        "modul.game": "Game Builder",
        "modul.app": "App Builder",
        "modul.foto": "Photo",
        "modul.wideo": "Video",
        "modul.glos": "Voice",
        "modul.modele": "Models",
        "modul.integracja": "Integration 235",
        "modul.prywatnosc": "Privacy",
        "modul.ustawienia": "Settings",
        "akcja.wyslij": "Send",
        "akcja.dalej": "Next",
        "akcja.od_nowa": "Restart",
        "akcja.zglos": "Report inappropriate content",
        "akcja.zapisano": "Settings saved.",
        "ustawienia.tytul": "Settings",
        "ustawienia.jezyk": "Interface language",
        "ustawienia.jezyk_pl": "Polski",
        "ustawienia.jezyk_en": "English",
        "ustawienia.rozmiar_tekstu": "Text size: {procent}%",
        "ustawienia.tryb_ciemny": "Dark mode",
        "ustawienia.tryb_systemowy": "System",
        "ustawienia.tryb_jasny": "Light",
        "ustawienia.tryb_ciemny_opcja": "Dark",
        "ustawienia.opis": "Settings apply immediately and are stored locally (settings category in data export). Text size adds to the Android system font scale.",
        "a11y.modul": "Module {nazwa}",
        "a11y.modul_wybrany": "Module {nazwa}, selected",
        "a11y.zmniejsz": "Decrease: {nazwa}",
        "a11y.zwieksz": "Increase: {nazwa}",
        "a11y.wybor": "{nazwa}: {opcja}",
        "a11y.wybor_wybrany": "{nazwa}: {opcja}, selected option",
        "a11y.wiadomosc": "Message field for the local chat",
        "a11y.limit_krokow": "Step limit",
        "a11y.retry": "Node retry",
        "a11y.rozmiar_tekstu": "Text size",
        "modul.wydajnosc": "Performance",
        "modul.wydanie": "Release",
        "karta.wspolne.limit_krokow": "  Step limit: {liczba}  ",
        "karta.wspolne.retry": "  Node retry: {liczba}  ",
        "karta.wydajnosc.tytul": "Performance and thermals",
        "karta.wydajnosc.intro": "Module budgets and the ADPF thermal guard (model: chatcore/performance.py). Device measurements: Perfetto and PowerManager thermal headroom on the phone.",
        "karta.wydajnosc.grupa_budzety": "Budgets\nChat: 50 ms / 64 MB, RAG: 100 ms / 128 MB\nGame/App Builder: 500 ms / 256 MB\nPhoto: 1000 ms / 384 MB, Video: 2000 ms / 512 MB\nVoice: 300 ms / 192 MB, Models: 100 ms / 1024 MB\nAPK without weights: 150 MB size budget",
        "karta.wydajnosc.grupa_termika": "ADPF thermals\nNONE/LIGHT: no limits, up to 8 threads\nMODERATE: inference degrades to 2 threads\nSEVERE: inference and export paused\nCRITICAL: light UI only, EMERGENCY: everything paused\nThermal headroom >= 1.0 treated as SEVERE",
        "karta.wydajnosc.grupa_benchmark": "Benchmark\nLocal smoke: RAG, chat, integration within budgets\nTime and peak-memory measurement of chatcore operations\nBudget violations are reported, not hidden",
        "karta.wydanie.tytul": "Release - gates before publishing",
        "karta.wydanie.intro": "Release checklist: docs/WYDANIE.md; local check: python3 -m chatcore.release_gate --run-tests. No LICENSE (decision 2026-12-30).",
        "karta.wydanie.grupa_przeszlo": "Passed\nLocal tests of all modules\nPlay AI policy: AI disclosure, reporting, provenance\nNOTICE: 37/37 items pinned by version\nPrivacy: Keystore, SHA-256 export, no secrets\nAccessibility: 48 dp, contentDescription, AA contrast\nPerformance: module budgets, ADPF thermals, 150 MB APK",
        "karta.wydanie.grupa_czeka": "Waiting\n16 KB: check_16kb.py verification on the built APK\nDevice: APK rebuild, phone, TalkBack\nGGUF weights: SHA-256 and license intake, Granite ready\nNDK: native llama.cpp f7b4d5d build, inference",
        "karta.wydanie.grupa_przed": "Before publishing\nrelease_gate --strict must return code 0\nRelease with R8 and your own signing key\nGoogle Play: separate decision, Data safety, AI disclosure",
        "karta.prywatnosc.tytul": "Privacy - security and data",
        "karta.prywatnosc.intro": "Own code chatcore/privacy.py; secrets only in Android Keystore, never in the repo, exports or logs.",
        "karta.prywatnosc.grupa_sejf": "Vault\nSecretVault contract: put/get/delete, names only in lists\nAndroid: AES-GCM key in Keystore, ciphertext stored locally\nExport rejects secret-looking keys (fail-closed)",
        "karta.prywatnosc.grupa_dane": "Data\nJSON export with SHA-256, import verifies hash and schema\nCategories: profile, chats, game/app projects, settings, memory\nDeleting a category or everything requires explicit USUN confirmation",
        "karta.prywatnosc.grupa_audyt": "Audit and backup\nAppend-only audit log with a hash chain\nGame/App Builder project backup: SHA-256 manifest\nFail-closed restore after verification",
        "karta.foto.tytul": "Photo - editing pipeline (14 repositories in the registry)",
        "karta.foto.intro": "Non-destructive operations, presets, export without GPS, batch queue (chatcore/photo_pipeline.py). GIMP 3 + darktable GPL behind the IPC/MCP firewall.",
        "karta.foto.grupa_presety": "Presets\nportrait: white balance 5500K, exposure +0.3 EV, denoise, sharpen\nlandscape: exposure -0.2 EV, strong sharpening\nnight: exposure +1.0 EV, denoise 0.8, 3800K\nblack-and-white and 800x800 thumbnail",
        "karta.foto.grupa_operacje": "Operations\ncrop / resize / rotate 90-180-270\nexposure EV -5..5, white_balance 2000..12000K\ndenoise 0..1, sharpen 0..3 - ranges validated\nthe original is never overwritten",
        "karta.foto.grupa_eksport": "Export\njpeg / png / webp / tiff, plan with sidecar JSON\nGPS removed from EXIF by default (privacy)\nqueue: many sources x preset, deduplication, retries",
        "karta.wideo.tytul": "Video - editing pipeline (4 repositories in the registry)",
        "karta.wideo.intro": "Timeline, subtitles, EDL/JSON/SRT export (chatcore/video_pipeline.py). Shotcut / Kdenlive GPL behind the IPC/MCP firewall.",
        "karta.wideo.grupa_os": "Timeline\nripple append of clips - no gaps on the track\nhead/tail trimming shifting the rest\nclip removal closing the gap, clip splitting\noverlap and timing validation on every track",
        "karta.wideo.grupa_napisy": "Subtitles\nSRT import/export, readability validation\nmax. 21 characters/s, min. 0.8 s, no overlaps\na subtitle past the timeline end blocks export",
        "karta.wideo.grupa_eksport": "Export\nEDL + JSON + SRT package for the studio adapter\ntimeline JSON both ways (roundtrip)\nfail-closed export on validation errors",
        "karta.glos.tytul": "Voice - STT/TTS pipeline (27 repositories in the registry)",
        "karta.glos.intro": "STT/TTS queue, Polish normalization, fail-closed consents (chatcore/voice_pipeline.py). TTS after license intake (Kokoro/Chatterbox), Piper as an external process.",
        "karta.glos.grupa_tts": "TTS\nPolish normalization: numbers, times, amounts in words\nsplitting into chunks, estimated duration, SHA-256 manifest\nvoice cloning only with valid consent - without consent no job is created",
        "karta.glos.grupa_stt": "STT\nWAV validation before queueing\nthe offline mock does not fake speech recognition\nwhisper.cpp after license and weights intake",
        "karta.glos.grupa_kolejka": "Queue\njob deduplication by content hash\nJSON results manifest with file hashes\nengine errors are reported, not hidden",
        "karta.modele.tytul": "GGUF models (26 model/RAG repositories)",
        "karta.modele.linie": "Catalog: Granite 4.0 (Apache-2.0), Gemma (Gemma Terms), DeepSeek-R1 distill (conditional), Falcon-H1 (conditional)\nManager: resumable downloads, fail-closed SHA-256, token in Keystore\nllama.cpp engine pinned at f7b4d5d; JNI/NDK skeleton ready\nWaiting: weights intake (SHA-256 per variant) and native build on device",
        "karta.integracja.tytul": "Integration of 235 repositories",
        "karta.integracja.linie": "Coverage 235/235: wave 1 = 30, wave 2 = 79, wave 3 = 95, wave 4 = 31\nDecisions: reference 110, own replacement 63, with attribution 37, copyleft firewall 17, rejections 7\n37/37 attribution items pinned by version, NOTICE complete\nDetails: docs/INTEGRACJA-WSZYSTKICH.md and docs/STATUS.md",
        "karta.game.tytul": "Chat+ Game Builder",
        "karta.game.podtytul": "Projects (JSON IR v1.0) — cost 0 zl, placeholder-first",
        "karta.game.podglad_ir": "JSON IR preview",
        "karta.agenci_runtime.tytul": "Agents — own runtime",
        "karta.agenci_runtime.linie": "Tool loop: planner -> tool -> result -> final\nGame roles: director, mechanics, narrative, QA\nApp roles: product, UX, data, QA\nSession memory: messages, facts, tool results",
        "karta.agenci_runtime.prog": "confirmOverUsd (cost confirmation threshold)",
        "karta.agenci_runtime.stopka": "Local tools cost 0 zl; paid BYOK adapters above the threshold require confirmation (fail-closed).",
        "karta.przegladarka.tytul": "Browser — own agent",
        "karta.przegladarka.linie": "Step plan: goto -> click -> type -> extract\nOffline page mock; real browser after device testing",
        "karta.przegladarka.zgoda_tak": "Consent for paid/sending actions: YES",
        "karta.przegladarka.zgoda_nie": "Consent for paid/sending actions: NO (fail-closed)",
        "karta.przegladarka.stopka": "pay/submit/send without human consent are not executed; a domain outside the allowlist blocks the plan.",
        "karta.workflow.tytul": "Workflow — own engine",
        "karta.workflow.linie": "Node graph: task -> condition -> task\nConditions: comparisons and and/or/not on variables, no eval\nLog: every node and every attempt with result/error",
        "karta.workflow.stopka": "A missing handler or a graph loop = fail-closed with a log entry.",
        "karta.agenci_llm.tytul": "Agents (local LLM)",
        "karta.agenci_llm.petla": "Loop: prompt -> model -> JSON IR validator -> fix",
        "karta.agenci_llm.role": "Director / GDD — game skeleton from the brief\nMechanics — logic nodes and variables\nNarrative — dialogue graph without dead ends\nQA / validator — fixes from validator errors",
        "karta.agenci_llm.stopka": "Engine: deterministic mock (offline, 0 zl). Target: llama.cpp GGUF after model SHA-256 verification.",
        "karta.kreator.tytul": "Game Wizard",
        "karta.kreator.podtytul": "Archetype + style + tier -> JSON IR (placeholder-first, 0 zl)",
        "karta.kreator.archetyp": "Archetype",
        "karta.kreator.styl": "Style",
        "karta.kreator.tier": "Tier",
        "karta.kreator.sceny_runner": "menu, run, 2 endings",
        "karta.kreator.sceny_platformer": "menu, level1, bridge (QTE fail-forward), shore, 2 endings",
        "karta.kreator.sceny_puzzle": "menu, board, hint, ending",
        "karta.kreator.sceny_narrative": "menu, 2 chapters (DAG, invisible choice), QTE fail-forward, 3 endings",
        "karta.kreator.sceny": "Scenes: {sceny}",
        "karta.kreator.budzet": "Asset budget per scene (QD): {mb} MB",
        "karta.kreator.stopka": "GDD: 16 sections, skeleton from the brief (draft/todo), section approval is a human gate.",
        "karta.podglad.tytul": "Game preview (Sandbox Preview)",
        "karta.podglad.ai": "AI-generated or AI-assisted content",
        "karta.podglad.brak_sceny": "Missing scene {id}",
        "karta.podglad.zmienne": "Variables: {wartosci}",
        "karta.podglad.zakonczenie": "Game ending.",
        "karta.podglad.qte_sukces": "QTE: success",
        "karta.podglad.qte_porazka": "QTE: failure",
        "karta.podglad.zgloszono": "Report accepted (audit log, Play AI policy gate).",
        "karta.appbuilder.tytul": "App Builder",
        "karta.appbuilder.podtytul": "Archetype -> app JSON IR -> Kotlin/Compose + .oxa package (0 zl)",
        "karta.appbuilder.archetyp": "App archetype",
        "karta.appbuilder.ekrany_lista": "list, details, edit (form)",
        "karta.appbuilder.ekrany_formularz": "form, thank-you",
        "karta.appbuilder.ekrany_dashboard": "dashboard with chart, list, edit",
        "karta.appbuilder.ekrany_czat": "AI chat (disclosure + reporting), settings",
        "karta.appbuilder.ekrany_sklep": "catalog, product, cart",
        "karta.appbuilder.ekrany_galeria": "gallery, preview (camera with rationale)",
        "karta.appbuilder.ekrany": "Screens: {ekrany}",
        "karta.appbuilder.stopka": "Validator: screen reachability, dead actions, minimal permissions, AI policy. Integration map of 235 repositories in docs/INTEGRACJA-WSZYSTKICH.md.",
        "karta.czat.tytul": "Local chat (Chat+)",
        "karta.czat.silnik": "Engine: {silnik}; llama.cpp: {stan}",
        "karta.czat.ty": "You",
        "karta.czat.wiadomosc": "Message",
    },
}

_PLACEHOLDER = re.compile(r"\{([a-z_]+)\}")


def placeholders(text: str) -> set[str]:
    return set(_PLACEHOLDER.findall(text))


def t(key: str, language: str = DEFAULT_LANGUAGE, **params: object) -> str:
    """Tekst dla klucza; fallback EN -> PL; brak w PL = KeyError."""
    if language not in LANGUAGES:
        raise ValueError(f"nieznany jezyk: {language}")
    text = STRINGS[language].get(key)
    if text is None:
        text = STRINGS[DEFAULT_LANGUAGE][key]
    return text.format(**params) if params else text


def module_keys() -> list[str]:
    return sorted(k for k in STRINGS[DEFAULT_LANGUAGE]
                  if k.startswith("modul."))


def validate_catalog() -> list[str]:
    """Lista problemow katalogu; pusta = katalog spojny."""
    problems: list[str] = []
    pl_keys = set(STRINGS[DEFAULT_LANGUAGE])
    for language in LANGUAGES:
        keys = set(STRINGS[language])
        for key in sorted(pl_keys - keys):
            problems.append(f"{language}: brak klucza {key}")
        for key in sorted(keys - pl_keys):
            problems.append(f"{language}: nadmiarowy klucz {key}")
        for key, text in sorted(STRINGS[language].items()):
            if not text.strip():
                problems.append(f"{language}: pusty tekst {key}")
            if key in pl_keys and placeholders(text) != placeholders(
                    STRINGS[DEFAULT_LANGUAGE][key]):
                problems.append(
                    f"{language}: placeholdery {key} niezgodne z PL")
    return problems
