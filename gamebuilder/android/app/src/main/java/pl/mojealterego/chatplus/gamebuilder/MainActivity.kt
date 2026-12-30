package pl.mojealterego.chatplus.gamebuilder

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.layout.Row
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.Typography
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import org.json.JSONObject


/**
 * Dostepnosc: kazdy przycisk ekranow idzie przez wrapper z celem
 * dotykowym min. 48 dp i opcjonalnym contentDescription dla
 * TalkBack (audyt: chatcore/accessibility.py, docs/DOSTEPNOSC-I-JEZYK.md).
 * Surowe Button/OutlinedButton tylko wewnatrz wrapperow.
 */
/**
 * Katalog tekstow PL/EN kart modulow — generowany z
 * chatcore/i18n.py (jedno zrodlo prawdy); zgodnosc pilnuja
 * testy chatcore/tests/test_i18n_karty.py. Nie edytowac recznie:
 * zmiana tekstu = zmiana w i18n.py + regeneracja tego bloku.
 */
private object Strings {
    val pl: Map<String, String> = mapOf(
        "naglowek.podtytul" to "Jedna aplikacja: czat lokalny, Game Builder, App Builder, foto, wideo, glos, modele i integracja 235 repozytoriow. Koszt 0 zl, offline-first.",
        "modul.czat" to "Czat",
        "modul.agenci" to "Agenci",
        "modul.przegladarka" to "Przegladarka",
        "modul.workflow" to "Workflow",
        "modul.game" to "Game Builder",
        "modul.app" to "App Builder",
        "modul.foto" to "Foto",
        "modul.wideo" to "Wideo",
        "modul.glos" to "Glos",
        "modul.modele" to "Modele",
        "modul.integracja" to "Integracja 235",
        "modul.prywatnosc" to "Prywatnosc",
        "modul.ustawienia" to "Ustawienia",
        "akcja.wyslij" to "Wyslij",
        "akcja.dalej" to "Dalej",
        "akcja.od_nowa" to "Od nowa",
        "akcja.zglos" to "Zglos nieodpowiednia tresc",
        "akcja.zapisano" to "Zapisano ustawienia.",
        "ustawienia.tytul" to "Ustawienia",
        "ustawienia.jezyk" to "Jezyk interfejsu",
        "ustawienia.jezyk_pl" to "Polski",
        "ustawienia.jezyk_en" to "English",
        "ustawienia.rozmiar_tekstu" to "Rozmiar tekstu: {procent}%",
        "ustawienia.tryb_ciemny" to "Tryb ciemny",
        "ustawienia.tryb_systemowy" to "Systemowy",
        "ustawienia.tryb_jasny" to "Jasny",
        "ustawienia.tryb_ciemny_opcja" to "Ciemny",
        "ustawienia.opis" to "Ustawienia dzialaja od razu i sa zapisywane lokalnie (kategoria ustawienia w eksporcie danych). Rozmiar tekstu doklada sie do ustawien systemowych Androida.",
        "a11y.modul" to "Modul {nazwa}",
        "a11y.modul_wybrany" to "Modul {nazwa}, wybrany",
        "a11y.zmniejsz" to "Zmniejsz: {nazwa}",
        "a11y.zwieksz" to "Zwieksz: {nazwa}",
        "a11y.wybor" to "{nazwa}: {opcja}",
        "a11y.wybor_wybrany" to "{nazwa}: {opcja}, wybrana opcja",
        "a11y.wiadomosc" to "Pole wiadomosci do czatu lokalnego",
        "a11y.limit_krokow" to "Limit krokow",
        "a11y.retry" to "Retry wezla",
        "a11y.rozmiar_tekstu" to "Rozmiar tekstu",
        "modul.wydajnosc" to "Wydajnosc",
        "modul.wydanie" to "Wydanie",
        "karta.wspolne.limit_krokow" to "  Limit krokow: {liczba}  ",
        "karta.wspolne.retry" to "  Retry wezla: {liczba}  ",
        "karta.wydajnosc.tytul" to "Wydajnosc i termika",
        "karta.wydajnosc.intro" to "Budzety modulow i straznik termiczny ADPF (model: chatcore/performance.py). Pomiary urzadzenia: Perfetto i PowerManager thermal headroom na telefonie.",
        "karta.wydajnosc.grupa_budzety" to "Budzety\nCzat: 50 ms / 64 MB, RAG: 100 ms / 128 MB\nGame/App Builder: 500 ms / 256 MB\nFoto: 1000 ms / 384 MB, Wideo: 2000 ms / 512 MB\nGlos: 300 ms / 192 MB, Modele: 100 ms / 1024 MB\nAPK bez wag: budzet rozmiaru 150 MB",
        "karta.wydajnosc.grupa_termika" to "Termika ADPF\nNONE/LIGHT: bez ograniczen, do 8 watkow\nMODERATE: inferencja degraduje do 2 watkow\nSEVERE: pauza inferencji i eksportu\nCRITICAL: tylko lekkie UI, EMERGENCY: pauza wszystkiego\nThermal headroom >= 1.0 traktowany jak SEVERE",
        "karta.wydajnosc.grupa_benchmark" to "Benchmark\nSmoke lokalny: RAG, czat, integracja w budzetach\nPomiar czasu i szczytu pamieci operacji chatcore\nNaruszenie budzetu raportowane, nie ukrywane",
        "karta.wydanie.tytul" to "Wydanie - bramki przed publikacja",
        "karta.wydanie.intro" to "Lista wydania: docs/WYDANIE.md; sprawdzenie lokalne: python3 -m chatcore.release_gate --run-tests. Bez LICENSE (decyzja 2026-12-30).",
        "karta.wydanie.grupa_przeszlo" to "Przeszlo\nTesty lokalne wszystkich modulow\nPlay AI policy: oznaczenie AI, zglaszanie, provenance\nNOTICE: 37/37 pozycji przypietych wersja\nPrywatnosc: Keystore, eksport SHA-256, brak sekretow\nDostepnosc: 48 dp, contentDescription, kontrast AA\nWydajnosc: budzety modulow, termika ADPF, APK 150 MB",
        "karta.wydanie.grupa_czeka" to "Czeka\n16 KB: weryfikacja check_16kb.py na zbudowanym APK\nUrzadzenie: przebudowa APK, telefon, TalkBack\nWagi GGUF: intake SHA-256 i licencji, Granite ready\nNDK: build natywny llama.cpp f7b4d5d, inferencja",
        "karta.wydanie.grupa_przed" to "Przed publikacja\nrelease_gate --strict ma dac kod 0\nRelease z R8 i wlasnym kluczem podpisywania\nGoogle Play: osobna decyzja, Data safety, AI disclosure",
        "karta.prywatnosc.tytul" to "Prywatnosc - bezpieczenstwo i dane",
        "karta.prywatnosc.intro" to "Kod wlasny chatcore/privacy.py; sekrety tylko w Android Keystore, nigdy w repo, eksportach ani logach.",
        "karta.prywatnosc.grupa_sejf" to "Sejf\nKontrakt SecretVault: put/get/delete, lista tylko nazw\nAndroid: klucz AES-GCM w Keystore, szyfrogram lokalnie\nEksport odrzuca klucze wygladajace na sekrety (fail-closed)",
        "karta.prywatnosc.grupa_dane" to "Dane\nEksport JSON z SHA-256, import weryfikuje hash i schemat\nKategorie: profil, czaty, projekty gry/aplikacji, ustawienia, pamiec\nUsuwanie kategorii lub calosci po jawnym potwierdzeniu USUN",
        "karta.prywatnosc.grupa_audyt" to "Audyt i kopia\nDziennik audytu append-only z lancuchem hashy\nKopia projektow Game/App Buildera: manifest SHA-256\nOdtwarzanie kopii fail-closed po weryfikacji",
        "karta.foto.tytul" to "Foto - potok edycji (14 repozytoriow w rejestrze)",
        "karta.foto.intro" to "Operacje niedestrukcyjne, presety, eksport bez GPS, kolejka wsadowa (chatcore/photo_pipeline.py). GIMP 3 + darktable GPL za zapora IPC/MCP.",
        "karta.foto.grupa_presety" to "Presety\nportret: balans bieli 5500K, ekspozycja +0.3 EV, odszumianie, wyostrzanie\nkrajobraz: ekspozycja -0.2 EV, mocne wyostrzanie\nnoc: ekspozycja +1.0 EV, odszumianie 0.8, 3800K\nczarno-biale i miniaturka 800x800",
        "karta.foto.grupa_operacje" to "Operacje\ncrop / resize / rotate 90-180-270\nexposure EV -5..5, white_balance 2000..12000K\ndenoise 0..1, sharpen 0..3 - zakresy walidowane\noryginal nigdy nie jest nadpisywany",
        "karta.foto.grupa_eksport" to "Eksport\njpeg / png / webp / tiff, plan z sidecar JSON\nGPS usuwany z EXIF domyslnie (prywatnosc)\nkolejka: wiele zrodel x preset, deduplikacja, ponowienia",
        "karta.wideo.tytul" to "Wideo - potok montazu (4 repozytoria w rejestrze)",
        "karta.wideo.intro" to "Os czasu, napisy, eksport EDL/JSON/SRT (chatcore/video_pipeline.py). Shotcut / Kdenlive GPL za zapora IPC/MCP.",
        "karta.wideo.grupa_os" to "Os czasu\ndopisywanie ujec ripple - bez luk na sciezce\nprzycinanie glowy/ogona z przesunieciem reszty\nusuwanie ujecia z domknieciem luki, podzial ujecia\nwalidacja nakladek i czasow na kazdej sciezce",
        "karta.wideo.grupa_napisy" to "Napisy\nSRT import/eksport, walidacja czytelnosci\nmaks. 21 znakow/s, min. 0.8 s, bez nachodzenia\nnapis poza koncem osi czasu blokuje eksport",
        "karta.wideo.grupa_eksport" to "Eksport\npakiet EDL + JSON + SRT dla adaptera studia\nJSON osi czasu w obie strony (roundtrip)\neksport fail-closed przy bledach walidacji",
        "karta.glos.tytul" to "Glos - potok STT/TTS (27 repozytoriow w rejestrze)",
        "karta.glos.intro" to "Kolejka STT/TTS, normalizacja PL, zgody fail-closed (chatcore/voice_pipeline.py). TTS po intake licencji (Kokoro/Chatterbox), Piper jako proces zewnetrzny.",
        "karta.glos.grupa_tts" to "TTS\nnormalizacja PL: liczby, godziny, kwoty slownie\ndzielenie na fragmenty, szacowany czas, manifest SHA-256\nklon glosu tylko z wazna zgoda - bez zgody zadanie nie powstaje",
        "karta.glos.grupa_stt" to "STT\nwalidacja WAV przed kolejkowaniem\nmock offline nie udaje rozpoznawania mowy\nwhisper.cpp po intake licencji i wag",
        "karta.glos.grupa_kolejka" to "Kolejka\ndeduplikacja zadan po hashu tresci\nmanifest wynikow JSON z hashami plikow\nbledy silnika raportowane, nie ukrywane",
        "karta.modele.tytul" to "Modele GGUF (26 repozytoriow modele/RAG)",
        "karta.modele.linie" to "Katalog: Granite 4.0 (Apache-2.0), Gemma (Gemma Terms), DeepSeek-R1 distill (warunkowo), Falcon-H1 (warunkowo)\nMenedzer: pobieranie wznawialne, SHA-256 fail-closed, token w Keystore\nSilnik llama.cpp przypiety f7b4d5d; szkielet JNI/NDK gotowy\nCzeka: intake wag (SHA-256 per wariant) i build natywny na urzadzeniu",
        "karta.integracja.tytul" to "Integracja 235 repozytoriow",
        "karta.integracja.linie" to "Pokrycie 235/235: fala 1 = 30, fala 2 = 79, fala 3 = 95, fala 4 = 31\nDecyzje: referencja 110, wlasny zamiennik 63, z atrybucja 37, zapora copyleft 17, odrzucenia 7\n37/37 pozycji z atrybucja przypietych wersja, NOTICE kompletny\nSzczegoly: docs/INTEGRACJA-WSZYSTKICH.md i docs/STATUS.md",
        "karta.game.tytul" to "Chat+ Game Builder",
        "karta.game.podtytul" to "Projekty (JSON IR v1.0) — koszt 0 zl, placeholder-first",
        "karta.game.podglad_ir" to "Podglad JSON IR",
        "karta.agenci_runtime.tytul" to "Agenci — runtime wlasny",
        "karta.agenci_runtime.linie" to "Petla narzedzi: planner -> narzedzie -> wynik -> final\nRole gry: rezyser, mechanika, narracja, QA\nRole aplikacji: produkt, UX, dane, QA\nPamiec sesji: wiadomosci, fakty, wyniki narzedzi",
        "karta.agenci_runtime.prog" to "confirmOverUsd (prog potwierdzenia kosztu)",
        "karta.agenci_runtime.stopka" to "Narzedzia lokalne kosztuja 0 zl; platne adaptery BYOK powyzej progu wymagaja potwierdzenia (fail-closed).",
        "karta.przegladarka.tytul" to "Przegladarka — agent wlasny",
        "karta.przegladarka.linie" to "Plan krokow: goto -> click -> type -> extract\nMock strony offline; prawdziwa przegladarka po tescie urzadzenia",
        "karta.przegladarka.zgoda_tak" to "Zgoda na platne/wysylke: TAK",
        "karta.przegladarka.zgoda_nie" to "Zgoda na platne/wysylke: NIE (fail-closed)",
        "karta.przegladarka.stopka" to "pay/submit/send bez zgody czlowieka nie sa wykonywane; domena poza allowlista blokuje plan.",
        "karta.workflow.tytul" to "Workflow — silnik wlasny",
        "karta.workflow.linie" to "Graf wezlow: task -> condition -> task\nWarunki: porownania i and/or/not na zmiennych, bez eval\nDziennik: kazdy wezel i kazda proba z wynikiem/bledem",
        "karta.workflow.stopka" to "Brak handlera albo petla w grafie = fail-closed z wpisem w dzienniku.",
        "karta.agenci_llm.tytul" to "Agenci (lokalny LLM)",
        "karta.agenci_llm.petla" to "Petla: prompt -> model -> walidator JSON IR -> poprawka",
        "karta.agenci_llm.role" to "Rezyser / GDD — szkielet gry z briefu\nMechanika — wezly logiki i zmienne\nNarracja — graf dialogow bez slepych uliczek\nQA / walidator — poprawki wg bledow walidatora",
        "karta.agenci_llm.stopka" to "Silnik: mock deterministyczny (offline, 0 zl). Docelowo llama.cpp GGUF po weryfikacji SHA-256 modelu.",
        "karta.kreator.tytul" to "Kreator Gier",
        "karta.kreator.podtytul" to "Archetyp + styl + tier -> JSON IR (placeholder-first, 0 zl)",
        "karta.kreator.archetyp" to "Archetyp",
        "karta.kreator.styl" to "Styl",
        "karta.kreator.tier" to "Tier",
        "karta.kreator.sceny_runner" to "menu, bieg, 2 zakonczenia",
        "karta.kreator.sceny_platformer" to "menu, poziom1, most (QTE fail-forward), brzeg, 2 zakonczenia",
        "karta.kreator.sceny_puzzle" to "menu, plansza, podpowiedz, zakonczenie",
        "karta.kreator.sceny_narrative" to "menu, 2 rozdzialy (DAG, wybor niewidoczny), QTE fail-forward, 3 zakonczenia",
        "karta.kreator.sceny" to "Sceny: {sceny}",
        "karta.kreator.budzet" to "Budzet assetow na scene (QD): {mb} MB",
        "karta.kreator.stopka" to "GDD: 16 sekcji, szkielet z briefu (draft/todo), zatwierdzenie sekcji to bramka czlowieka.",
        "karta.podglad.tytul" to "Podglad gry (Sandbox Preview)",
        "karta.podglad.ai" to "Tresc wygenerowana lub wspierana przez AI",
        "karta.podglad.brak_sceny" to "Brak sceny {id}",
        "karta.podglad.zmienne" to "Zmienne: {wartosci}",
        "karta.podglad.zakonczenie" to "Zakonczenie gry.",
        "karta.podglad.qte_sukces" to "QTE: sukces",
        "karta.podglad.qte_porazka" to "QTE: porazka",
        "karta.podglad.zgloszono" to "Zgloszenie przyjete (log audytu, bramka Play AI policy).",
        "karta.appbuilder.tytul" to "App Builder",
        "karta.appbuilder.podtytul" to "Archetyp -> JSON IR aplikacji -> Kotlin/Compose + paczka .oxa (0 zl)",
        "karta.appbuilder.archetyp" to "Archetyp aplikacji",
        "karta.appbuilder.ekrany_lista" to "lista, szczegoly, edycja (formularz)",
        "karta.appbuilder.ekrany_formularz" to "formularz, dziekujemy",
        "karta.appbuilder.ekrany_dashboard" to "dashboard z wykresem, lista, edycja",
        "karta.appbuilder.ekrany_czat" to "czat AI (oznaczenie + zglaszanie), ustawienia",
        "karta.appbuilder.ekrany_sklep" to "katalog, produkt, koszyk",
        "karta.appbuilder.ekrany_galeria" to "galeria, podglad (kamera z uzasadnieniem)",
        "karta.appbuilder.ekrany" to "Ekrany: {ekrany}",
        "karta.appbuilder.stopka" to "Walidator: osiagalnosc ekranow, martwe akcje, uprawnienia minimalne, AI policy. Mapa integracji 235 repozytoriow w docs/INTEGRACJA-WSZYSTKICH.md.",
        "karta.czat.tytul" to "Czat lokalny (Chat+)",
        "karta.czat.silnik" to "Silnik: {silnik}; llama.cpp: {stan}",
        "karta.czat.ty" to "Ty",
        "karta.czat.wiadomosc" to "Wiadomosc",
    )
    val en: Map<String, String> = mapOf(
        "naglowek.podtytul" to "One app: local chat, Game Builder, App Builder, photo, video, voice, models and integration of 235 repositories. Cost 0 zl, offline-first.",
        "modul.czat" to "Chat",
        "modul.agenci" to "Agents",
        "modul.przegladarka" to "Browser",
        "modul.workflow" to "Workflow",
        "modul.game" to "Game Builder",
        "modul.app" to "App Builder",
        "modul.foto" to "Photo",
        "modul.wideo" to "Video",
        "modul.glos" to "Voice",
        "modul.modele" to "Models",
        "modul.integracja" to "Integration 235",
        "modul.prywatnosc" to "Privacy",
        "modul.ustawienia" to "Settings",
        "akcja.wyslij" to "Send",
        "akcja.dalej" to "Next",
        "akcja.od_nowa" to "Restart",
        "akcja.zglos" to "Report inappropriate content",
        "akcja.zapisano" to "Settings saved.",
        "ustawienia.tytul" to "Settings",
        "ustawienia.jezyk" to "Interface language",
        "ustawienia.jezyk_pl" to "Polski",
        "ustawienia.jezyk_en" to "English",
        "ustawienia.rozmiar_tekstu" to "Text size: {procent}%",
        "ustawienia.tryb_ciemny" to "Dark mode",
        "ustawienia.tryb_systemowy" to "System",
        "ustawienia.tryb_jasny" to "Light",
        "ustawienia.tryb_ciemny_opcja" to "Dark",
        "ustawienia.opis" to "Settings apply immediately and are stored locally (settings category in data export). Text size adds to the Android system font scale.",
        "a11y.modul" to "Module {nazwa}",
        "a11y.modul_wybrany" to "Module {nazwa}, selected",
        "a11y.zmniejsz" to "Decrease: {nazwa}",
        "a11y.zwieksz" to "Increase: {nazwa}",
        "a11y.wybor" to "{nazwa}: {opcja}",
        "a11y.wybor_wybrany" to "{nazwa}: {opcja}, selected option",
        "a11y.wiadomosc" to "Message field for the local chat",
        "a11y.limit_krokow" to "Step limit",
        "a11y.retry" to "Node retry",
        "a11y.rozmiar_tekstu" to "Text size",
        "modul.wydajnosc" to "Performance",
        "modul.wydanie" to "Release",
        "karta.wspolne.limit_krokow" to "  Step limit: {liczba}  ",
        "karta.wspolne.retry" to "  Node retry: {liczba}  ",
        "karta.wydajnosc.tytul" to "Performance and thermals",
        "karta.wydajnosc.intro" to "Module budgets and the ADPF thermal guard (model: chatcore/performance.py). Device measurements: Perfetto and PowerManager thermal headroom on the phone.",
        "karta.wydajnosc.grupa_budzety" to "Budgets\nChat: 50 ms / 64 MB, RAG: 100 ms / 128 MB\nGame/App Builder: 500 ms / 256 MB\nPhoto: 1000 ms / 384 MB, Video: 2000 ms / 512 MB\nVoice: 300 ms / 192 MB, Models: 100 ms / 1024 MB\nAPK without weights: 150 MB size budget",
        "karta.wydajnosc.grupa_termika" to "ADPF thermals\nNONE/LIGHT: no limits, up to 8 threads\nMODERATE: inference degrades to 2 threads\nSEVERE: inference and export paused\nCRITICAL: light UI only, EMERGENCY: everything paused\nThermal headroom >= 1.0 treated as SEVERE",
        "karta.wydajnosc.grupa_benchmark" to "Benchmark\nLocal smoke: RAG, chat, integration within budgets\nTime and peak-memory measurement of chatcore operations\nBudget violations are reported, not hidden",
        "karta.wydanie.tytul" to "Release - gates before publishing",
        "karta.wydanie.intro" to "Release checklist: docs/WYDANIE.md; local check: python3 -m chatcore.release_gate --run-tests. No LICENSE (decision 2026-12-30).",
        "karta.wydanie.grupa_przeszlo" to "Passed\nLocal tests of all modules\nPlay AI policy: AI disclosure, reporting, provenance\nNOTICE: 37/37 items pinned by version\nPrivacy: Keystore, SHA-256 export, no secrets\nAccessibility: 48 dp, contentDescription, AA contrast\nPerformance: module budgets, ADPF thermals, 150 MB APK",
        "karta.wydanie.grupa_czeka" to "Waiting\n16 KB: check_16kb.py verification on the built APK\nDevice: APK rebuild, phone, TalkBack\nGGUF weights: SHA-256 and license intake, Granite ready\nNDK: native llama.cpp f7b4d5d build, inference",
        "karta.wydanie.grupa_przed" to "Before publishing\nrelease_gate --strict must return code 0\nRelease with R8 and your own signing key\nGoogle Play: separate decision, Data safety, AI disclosure",
        "karta.prywatnosc.tytul" to "Privacy - security and data",
        "karta.prywatnosc.intro" to "Own code chatcore/privacy.py; secrets only in Android Keystore, never in the repo, exports or logs.",
        "karta.prywatnosc.grupa_sejf" to "Vault\nSecretVault contract: put/get/delete, names only in lists\nAndroid: AES-GCM key in Keystore, ciphertext stored locally\nExport rejects secret-looking keys (fail-closed)",
        "karta.prywatnosc.grupa_dane" to "Data\nJSON export with SHA-256, import verifies hash and schema\nCategories: profile, chats, game/app projects, settings, memory\nDeleting a category or everything requires explicit USUN confirmation",
        "karta.prywatnosc.grupa_audyt" to "Audit and backup\nAppend-only audit log with a hash chain\nGame/App Builder project backup: SHA-256 manifest\nFail-closed restore after verification",
        "karta.foto.tytul" to "Photo - editing pipeline (14 repositories in the registry)",
        "karta.foto.intro" to "Non-destructive operations, presets, export without GPS, batch queue (chatcore/photo_pipeline.py). GIMP 3 + darktable GPL behind the IPC/MCP firewall.",
        "karta.foto.grupa_presety" to "Presets\nportrait: white balance 5500K, exposure +0.3 EV, denoise, sharpen\nlandscape: exposure -0.2 EV, strong sharpening\nnight: exposure +1.0 EV, denoise 0.8, 3800K\nblack-and-white and 800x800 thumbnail",
        "karta.foto.grupa_operacje" to "Operations\ncrop / resize / rotate 90-180-270\nexposure EV -5..5, white_balance 2000..12000K\ndenoise 0..1, sharpen 0..3 - ranges validated\nthe original is never overwritten",
        "karta.foto.grupa_eksport" to "Export\njpeg / png / webp / tiff, plan with sidecar JSON\nGPS removed from EXIF by default (privacy)\nqueue: many sources x preset, deduplication, retries",
        "karta.wideo.tytul" to "Video - editing pipeline (4 repositories in the registry)",
        "karta.wideo.intro" to "Timeline, subtitles, EDL/JSON/SRT export (chatcore/video_pipeline.py). Shotcut / Kdenlive GPL behind the IPC/MCP firewall.",
        "karta.wideo.grupa_os" to "Timeline\nripple append of clips - no gaps on the track\nhead/tail trimming shifting the rest\nclip removal closing the gap, clip splitting\noverlap and timing validation on every track",
        "karta.wideo.grupa_napisy" to "Subtitles\nSRT import/export, readability validation\nmax. 21 characters/s, min. 0.8 s, no overlaps\na subtitle past the timeline end blocks export",
        "karta.wideo.grupa_eksport" to "Export\nEDL + JSON + SRT package for the studio adapter\ntimeline JSON both ways (roundtrip)\nfail-closed export on validation errors",
        "karta.glos.tytul" to "Voice - STT/TTS pipeline (27 repositories in the registry)",
        "karta.glos.intro" to "STT/TTS queue, Polish normalization, fail-closed consents (chatcore/voice_pipeline.py). TTS after license intake (Kokoro/Chatterbox), Piper as an external process.",
        "karta.glos.grupa_tts" to "TTS\nPolish normalization: numbers, times, amounts in words\nsplitting into chunks, estimated duration, SHA-256 manifest\nvoice cloning only with valid consent - without consent no job is created",
        "karta.glos.grupa_stt" to "STT\nWAV validation before queueing\nthe offline mock does not fake speech recognition\nwhisper.cpp after license and weights intake",
        "karta.glos.grupa_kolejka" to "Queue\njob deduplication by content hash\nJSON results manifest with file hashes\nengine errors are reported, not hidden",
        "karta.modele.tytul" to "GGUF models (26 model/RAG repositories)",
        "karta.modele.linie" to "Catalog: Granite 4.0 (Apache-2.0), Gemma (Gemma Terms), DeepSeek-R1 distill (conditional), Falcon-H1 (conditional)\nManager: resumable downloads, fail-closed SHA-256, token in Keystore\nllama.cpp engine pinned at f7b4d5d; JNI/NDK skeleton ready\nWaiting: weights intake (SHA-256 per variant) and native build on device",
        "karta.integracja.tytul" to "Integration of 235 repositories",
        "karta.integracja.linie" to "Coverage 235/235: wave 1 = 30, wave 2 = 79, wave 3 = 95, wave 4 = 31\nDecisions: reference 110, own replacement 63, with attribution 37, copyleft firewall 17, rejections 7\n37/37 attribution items pinned by version, NOTICE complete\nDetails: docs/INTEGRACJA-WSZYSTKICH.md and docs/STATUS.md",
        "karta.game.tytul" to "Chat+ Game Builder",
        "karta.game.podtytul" to "Projects (JSON IR v1.0) — cost 0 zl, placeholder-first",
        "karta.game.podglad_ir" to "JSON IR preview",
        "karta.agenci_runtime.tytul" to "Agents — own runtime",
        "karta.agenci_runtime.linie" to "Tool loop: planner -> tool -> result -> final\nGame roles: director, mechanics, narrative, QA\nApp roles: product, UX, data, QA\nSession memory: messages, facts, tool results",
        "karta.agenci_runtime.prog" to "confirmOverUsd (cost confirmation threshold)",
        "karta.agenci_runtime.stopka" to "Local tools cost 0 zl; paid BYOK adapters above the threshold require confirmation (fail-closed).",
        "karta.przegladarka.tytul" to "Browser — own agent",
        "karta.przegladarka.linie" to "Step plan: goto -> click -> type -> extract\nOffline page mock; real browser after device testing",
        "karta.przegladarka.zgoda_tak" to "Consent for paid/sending actions: YES",
        "karta.przegladarka.zgoda_nie" to "Consent for paid/sending actions: NO (fail-closed)",
        "karta.przegladarka.stopka" to "pay/submit/send without human consent are not executed; a domain outside the allowlist blocks the plan.",
        "karta.workflow.tytul" to "Workflow — own engine",
        "karta.workflow.linie" to "Node graph: task -> condition -> task\nConditions: comparisons and and/or/not on variables, no eval\nLog: every node and every attempt with result/error",
        "karta.workflow.stopka" to "A missing handler or a graph loop = fail-closed with a log entry.",
        "karta.agenci_llm.tytul" to "Agents (local LLM)",
        "karta.agenci_llm.petla" to "Loop: prompt -> model -> JSON IR validator -> fix",
        "karta.agenci_llm.role" to "Director / GDD — game skeleton from the brief\nMechanics — logic nodes and variables\nNarrative — dialogue graph without dead ends\nQA / validator — fixes from validator errors",
        "karta.agenci_llm.stopka" to "Engine: deterministic mock (offline, 0 zl). Target: llama.cpp GGUF after model SHA-256 verification.",
        "karta.kreator.tytul" to "Game Wizard",
        "karta.kreator.podtytul" to "Archetype + style + tier -> JSON IR (placeholder-first, 0 zl)",
        "karta.kreator.archetyp" to "Archetype",
        "karta.kreator.styl" to "Style",
        "karta.kreator.tier" to "Tier",
        "karta.kreator.sceny_runner" to "menu, run, 2 endings",
        "karta.kreator.sceny_platformer" to "menu, level1, bridge (QTE fail-forward), shore, 2 endings",
        "karta.kreator.sceny_puzzle" to "menu, board, hint, ending",
        "karta.kreator.sceny_narrative" to "menu, 2 chapters (DAG, invisible choice), QTE fail-forward, 3 endings",
        "karta.kreator.sceny" to "Scenes: {sceny}",
        "karta.kreator.budzet" to "Asset budget per scene (QD): {mb} MB",
        "karta.kreator.stopka" to "GDD: 16 sections, skeleton from the brief (draft/todo), section approval is a human gate.",
        "karta.podglad.tytul" to "Game preview (Sandbox Preview)",
        "karta.podglad.ai" to "AI-generated or AI-assisted content",
        "karta.podglad.brak_sceny" to "Missing scene {id}",
        "karta.podglad.zmienne" to "Variables: {wartosci}",
        "karta.podglad.zakonczenie" to "Game ending.",
        "karta.podglad.qte_sukces" to "QTE: success",
        "karta.podglad.qte_porazka" to "QTE: failure",
        "karta.podglad.zgloszono" to "Report accepted (audit log, Play AI policy gate).",
        "karta.appbuilder.tytul" to "App Builder",
        "karta.appbuilder.podtytul" to "Archetype -> app JSON IR -> Kotlin/Compose + .oxa package (0 zl)",
        "karta.appbuilder.archetyp" to "App archetype",
        "karta.appbuilder.ekrany_lista" to "list, details, edit (form)",
        "karta.appbuilder.ekrany_formularz" to "form, thank-you",
        "karta.appbuilder.ekrany_dashboard" to "dashboard with chart, list, edit",
        "karta.appbuilder.ekrany_czat" to "AI chat (disclosure + reporting), settings",
        "karta.appbuilder.ekrany_sklep" to "catalog, product, cart",
        "karta.appbuilder.ekrany_galeria" to "gallery, preview (camera with rationale)",
        "karta.appbuilder.ekrany" to "Screens: {ekrany}",
        "karta.appbuilder.stopka" to "Validator: screen reachability, dead actions, minimal permissions, AI policy. Integration map of 235 repositories in docs/INTEGRACJA-WSZYSTKICH.md.",
        "karta.czat.tytul" to "Local chat (Chat+)",
        "karta.czat.silnik" to "Engine: {silnik}; llama.cpp: {stan}",
        "karta.czat.ty" to "You",
        "karta.czat.wiadomosc" to "Message",
    )
}

/** Tekst z katalogu; placeholdery {nazwa} podmieniane z params. */
private fun tr(language: String, key: String,
               vararg params: Pair<String, Any>): String {
    var text = (if (language == "en") Strings.en else Strings.pl)[key]
        ?: Strings.pl[key] ?: key
    params.forEach { (name, value) ->
        text = text.replace("{$name}", value.toString()) }
    return text
}

/** Grupa karty operacji: pierwsza linia katalogu = nazwa grupy. */
private fun cardGroup(language: String, key: String):
        Pair<String, List<String>> {
    val lines = tr(language, key).lines()
    return lines.first() to lines.drop(1)
}

@Composable
private fun A11yButton(
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    contentDescription: String? = null,
    content: @Composable () -> Unit
) {
    Button(
        onClick = onClick,
        modifier = modifier
            .heightIn(min = 48.dp)
            .then(if (contentDescription != null)
                Modifier.semantics { this.contentDescription = contentDescription }
                else Modifier),
        content = content
    )
}

@Composable
private fun A11yOutlinedButton(
    onClick: () -> Unit,
    modifier: Modifier = Modifier,
    contentDescription: String? = null,
    content: @Composable () -> Unit
) {
    OutlinedButton(
        onClick = onClick,
        modifier = modifier
            .heightIn(min = 48.dp)
            .then(if (contentDescription != null)
                Modifier.semantics { this.contentDescription = contentDescription }
                else Modifier),
        content = content
    )
}

/** Skala tekstu z Ustawien, dokladana do systemowej skali czcionki. */
private fun scaledTypography(scale: Float): Typography {
    val base = Typography()
    return base.copy(
        headlineMedium = base.headlineMedium.copy(
            fontSize = base.headlineMedium.fontSize * scale),
        titleLarge = base.titleLarge.copy(
            fontSize = base.titleLarge.fontSize * scale),
        titleMedium = base.titleMedium.copy(
            fontSize = base.titleMedium.fontSize * scale),
        bodyLarge = base.bodyLarge.copy(
            fontSize = base.bodyLarge.fontSize * scale),
        bodyMedium = base.bodyMedium.copy(
            fontSize = base.bodyMedium.fontSize * scale),
        bodySmall = base.bodySmall.copy(
            fontSize = base.bodySmall.fontSize * scale)
    )
}

/**
 * Punkt 2 planu MVP: szkielet aplikacji.
 * Ekran Game Buildera: lista projektow i podglad JSON IR
 * przykladowego projektu (assets/mala-gra-2d.json, ten sam plik co
 * gamebuilder/examples/). Edytor no-code, lokalny LLM i eksport
 * Godot dochodza w kolejnych punktach planu.
 */
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent { ChatPlusApp() }
    }
}

private data class ProjectPreview(
    val title: String,
    val archetype: String,
    val tier: String,
    val sceneTitles: List<String>,
    val rawJson: String
)

/**
 * Konsolidacja Chat+: nawigacja modulow w jednym szkielecie.
 * Moduly odpowiadaja mapie integracji 235 repozytoriow
 * (docs/INTEGRACJA-WSZYSTKICH.md, docs/STATUS.md).
 */
private enum class ChatModule(val key: String) {
    CZAT("modul.czat"), AGENCI("modul.agenci"),
    PRZEGLADARKA("modul.przegladarka"),
    WORKFLOW("modul.workflow"), GAME("modul.game"),
    APP("modul.app"),
    FOTO("modul.foto"), WIDEO("modul.wideo"), GLOS("modul.glos"),
    MODELE("modul.modele"), INTEGRACJA("modul.integracja"),
    PRYWATNOSC("modul.prywatnosc"), USTAWIENIA("modul.ustawienia"),
    WYDAJNOSC("modul.wydajnosc"),
    WYDANIE("modul.wydanie");

    fun label(language: String): String = tr(language, key)
}

@Composable
private fun ChatPlusApp() {
    // Ustawienia (model: chatcore/settings.py, katalog tekstow
    // chatcore/i18n.py): jezyk PL/EN, skala tekstu, tryb ciemny.
    // Stan lokalny szkieletu; trwaly zapis dochodzi z DataStore.
    var module by remember { mutableStateOf(ChatModule.CZAT) }
    var language by remember { mutableStateOf("pl") }
    var textScale by remember { mutableStateOf(1.0f) }
    var themeMode by remember { mutableStateOf("system") }
    val dark = when (themeMode) {
        "dark" -> true
        "light" -> false
        else -> isSystemInDarkTheme()
    }
    MaterialTheme(
        colorScheme = if (dark) darkColorScheme() else lightColorScheme(),
        typography = scaledTypography(textScale)
    ) {
    Surface(modifier = Modifier.fillMaxSize()) {
    Column(modifier = Modifier.fillMaxSize()) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text("Chat+", style = MaterialTheme.typography.headlineMedium,
                modifier = Modifier.semantics { heading() })
            Text(
                tr(language, "naglowek.podtytul"),
                style = MaterialTheme.typography.bodyMedium
            )
        }
        Row(
            modifier = Modifier
                .horizontalScroll(rememberScrollState())
                .padding(horizontal = 16.dp)
        ) {
            ChatModule.values().forEach { m ->
                val label = m.label(language)
                if (m == module) {
                    A11yButton(onClick = { module = m },
                        modifier = Modifier.padding(end = 6.dp),
                        contentDescription =
                            tr(language, "a11y.modul_wybrany",
                                "nazwa" to label)) { Text(label) }
                } else {
                    A11yOutlinedButton(onClick = { module = m },
                        modifier = Modifier.padding(end = 6.dp),
                        contentDescription =
                            tr(language, "a11y.modul",
                                "nazwa" to label)) { Text(label) }
                }
            }
        }
        when (module) {
            ChatModule.CZAT -> ModuleScreen { ChatCard(language) }
            ChatModule.AGENCI -> ModuleScreen { AgentsRuntimeCard(language) }
            ChatModule.PRZEGLADARKA -> ModuleScreen { BrowserAgentCard(language) }
            ChatModule.WORKFLOW -> ModuleScreen { WorkflowCard(language) }
            ChatModule.GAME -> GameBuilderScreen(language)
            ChatModule.APP -> ModuleScreen { AppBuilderCard(language) }
            ChatModule.FOTO -> ModuleScreen { FotoCard(language) }
            ChatModule.WIDEO -> ModuleScreen { WideoCard(language) }
            ChatModule.GLOS -> ModuleScreen { GlosCard(language) }
            ChatModule.MODELE -> ModuleScreen { ModeleCard(language) }
            ChatModule.INTEGRACJA -> ModuleScreen { IntegracjaCard(language) }
            ChatModule.PRYWATNOSC -> ModuleScreen { PrywatnoscCard(language) }
            ChatModule.WYDAJNOSC -> ModuleScreen { WydajnoscCard(language) }
            ChatModule.WYDANIE -> ModuleScreen { WydanieCard(language) }
            ChatModule.USTAWIENIA -> ModuleScreen {
                UstawieniaCard(
                    language = language,
                    onLanguage = { language = it },
                    textScale = textScale,
                    onTextScale = { textScale = it },
                    themeMode = themeMode,
                    onThemeMode = { themeMode = it }
                )
            }
        }
    }
    }
    }
}

@Composable
private fun UstawieniaCard(
    language: String,
    onLanguage: (String) -> Unit,
    textScale: Float,
    onTextScale: (Float) -> Unit,
    themeMode: String,
    onThemeMode: (String) -> Unit
) {
    // Ekran Ustawienia: jezyk PL/EN, rozmiar tekstu 85-150%,
    // tryb ciemny systemowy/jasny/ciemny. Model i walidacja:
    // chatcore/settings.py; teksty: chatcore/i18n.py.
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "ustawienia.tytul"),
                style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() })
            ChoiceRow(
                language,
                tr(language, "ustawienia.jezyk"),
                listOf(tr(language, "ustawienia.jezyk_pl"),
                    tr(language, "ustawienia.jezyk_en")),
                tr(language, if (language == "en")
                    "ustawienia.jezyk_en" else "ustawienia.jezyk_pl")
            ) { onLanguage(if (it == tr(language, "ustawienia.jezyk_en"))
                "en" else "pl") }
            Text(
                tr(language, "ustawienia.rozmiar_tekstu",
                    "procent" to (textScale * 100).toInt()),
                style = MaterialTheme.typography.titleSmall
            )
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                A11yOutlinedButton(
                    onClick = {
                        onTextScale((textScale - 0.05f).coerceAtLeast(0.85f)) },
                    contentDescription = tr(language, "a11y.zmniejsz",
                        "nazwa" to tr(language, "a11y.rozmiar_tekstu"))
                ) { Text("-") }
                A11yOutlinedButton(
                    onClick = {
                        onTextScale((textScale + 0.05f).coerceAtMost(1.50f)) },
                    modifier = Modifier.padding(start = 6.dp),
                    contentDescription = tr(language, "a11y.zwieksz",
                        "nazwa" to tr(language, "a11y.rozmiar_tekstu"))
                ) { Text("+") }
            }
            ChoiceRow(
                language,
                tr(language, "ustawienia.tryb_ciemny"),
                listOf(tr(language, "ustawienia.tryb_systemowy"),
                    tr(language, "ustawienia.tryb_jasny"),
                    tr(language, "ustawienia.tryb_ciemny_opcja")),
                tr(language, when (themeMode) {
                    "light" -> "ustawienia.tryb_jasny"
                    "dark" -> "ustawienia.tryb_ciemny_opcja"
                    else -> "ustawienia.tryb_systemowy"
                })
            ) {
                onThemeMode(when (it) {
                    tr(language, "ustawienia.tryb_jasny") -> "light"
                    tr(language, "ustawienia.tryb_ciemny_opcja") -> "dark"
                    else -> "system"
                })
            }
            Text(
                tr(language, "ustawienia.opis"),
                style = MaterialTheme.typography.bodySmall
            )
        }
    }
}

@Composable
private fun ModuleScreen(content: @Composable () -> Unit) {
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(16.dp)
    ) { content() }
}

@Composable
private fun InfoCard(title: String, lines: List<String>) {
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(title, style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() })
            lines.forEach { Text("- $it") }
        }
    }
}

@Composable
private fun OperationListCard(
    title: String,
    intro: String,
    groups: List<Pair<String, List<String>>>
) {
    var selected by remember { mutableStateOf(groups.first().first) }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(title, style = MaterialTheme.typography.titleLarge,
                modifier = Modifier.semantics { heading() })
            Text(intro)
            Row(modifier = Modifier.horizontalScroll(rememberScrollState())) {
                groups.forEach { (name, _) ->
                    if (name == selected) {
                        A11yButton(onClick = { selected = name }) { Text(name) }
                    } else {
                        A11yOutlinedButton(onClick = { selected = name }) {
                            Text(name)
                        }
                    }
                }
            }
            groups.first { it.first == selected }.second.forEach { op ->
                Text("- $op")
            }
        }
    }
}



@Composable
private fun WydajnoscCard(language: String) = OperationListCard(
    tr(language, "karta.wydajnosc.tytul"),
    tr(language, "karta.wydajnosc.intro"),
    listOf(
        cardGroup(language, "karta.wydajnosc.grupa_budzety"),
        cardGroup(language, "karta.wydajnosc.grupa_termika"),
        cardGroup(language, "karta.wydajnosc.grupa_benchmark")
    )
)

@Composable
private fun WydanieCard(language: String) = OperationListCard(
    tr(language, "karta.wydanie.tytul"),
    tr(language, "karta.wydanie.intro"),
    listOf(
        cardGroup(language, "karta.wydanie.grupa_przeszlo"),
        cardGroup(language, "karta.wydanie.grupa_czeka"),
        cardGroup(language, "karta.wydanie.grupa_przed")
    )
)

@Composable
private fun PrywatnoscCard(language: String) = OperationListCard(
    tr(language, "karta.prywatnosc.tytul"),
    tr(language, "karta.prywatnosc.intro"),
    listOf(
        cardGroup(language, "karta.prywatnosc.grupa_sejf"),
        cardGroup(language, "karta.prywatnosc.grupa_dane"),
        cardGroup(language, "karta.prywatnosc.grupa_audyt")
    )
)

@Composable
private fun FotoCard(language: String) = OperationListCard(
    tr(language, "karta.foto.tytul"),
    tr(language, "karta.foto.intro"),
    listOf(
        cardGroup(language, "karta.foto.grupa_presety"),
        cardGroup(language, "karta.foto.grupa_operacje"),
        cardGroup(language, "karta.foto.grupa_eksport")
    )
)

@Composable
private fun WideoCard(language: String) = OperationListCard(
    tr(language, "karta.wideo.tytul"),
    tr(language, "karta.wideo.intro"),
    listOf(
        cardGroup(language, "karta.wideo.grupa_os"),
        cardGroup(language, "karta.wideo.grupa_napisy"),
        cardGroup(language, "karta.wideo.grupa_eksport")
    )
)

@Composable
private fun GlosCard(language: String) = OperationListCard(
    tr(language, "karta.glos.tytul"),
    tr(language, "karta.glos.intro"),
    listOf(
        cardGroup(language, "karta.glos.grupa_tts"),
        cardGroup(language, "karta.glos.grupa_stt"),
        cardGroup(language, "karta.glos.grupa_kolejka")
    )
)

@Composable
private fun ModeleCard(language: String) = InfoCard(
    tr(language, "karta.modele.tytul"),
    tr(language, "karta.modele.linie").lines())

@Composable
private fun IntegracjaCard(language: String) = InfoCard(
    tr(language, "karta.integracja.tytul"),
    tr(language, "karta.integracja.linie").lines())


@Composable
private fun GameBuilderScreen(language: String) {
    val context = LocalContext.current
    val project = remember {
        val raw = context.assets.open("mala-gra-2d.json").bufferedReader().readText()
        val root = JSONObject(raw)
        val meta = root.getJSONObject("project")
        val scenes = root.getJSONArray("scenes")
        ProjectPreview(
            title = meta.getString("title"),
            archetype = meta.getString("archetype"),
            tier = meta.getString("tier"),
            sceneTitles = (0 until scenes.length()).map {
                val s = scenes.getJSONObject(it)
                "${s.getString("id")} (${s.getString("kind")}): ${s.getString("title")}"
            },
            rawJson = raw
        )
    }
    Column(
        modifier = Modifier
            .fillMaxSize()
            .verticalScroll(rememberScrollState())
            .padding(16.dp)
    ) {
        Text(tr(language, "karta.game.tytul"), style = MaterialTheme.typography.headlineMedium)
        Text(
            tr(language, "karta.game.podtytul"),
            style = MaterialTheme.typography.bodyMedium,
            modifier = Modifier.padding(vertical = 8.dp)
        )
        Card(modifier = Modifier.padding(vertical = 8.dp)) {
            Column(modifier = Modifier.padding(16.dp)) {
                Text(project.title, style = MaterialTheme.typography.titleLarge)
                Text("${project.archetype} / ${project.tier}")
                project.sceneTitles.forEach { Text("- $it") }
            }
        }
        WizardCard(language)
        PreviewCard(language, project.rawJson)
        AgentsCard(language)
        Text(tr(language, "karta.game.podglad_ir"), style = MaterialTheme.typography.titleMedium)
        Text(
            project.rawJson,
            fontFamily = FontFamily.Monospace,
            style = MaterialTheme.typography.bodySmall,
            modifier = Modifier.padding(top = 8.dp)
        )
    }
}


@Composable
private fun AgentsRuntimeCard(language: String) {
    // Wlasny runtime agentow (chatcore/agents_runtime.py): petla
    // narzedzi, limity krokow/kosztu, bramka confirmOverUsd,
    // pamiec sesji. Orkiestracja rol: chatcore/orchestration.py.
    var steps by remember { mutableStateOf(12) }
    var confirmOver by remember { mutableStateOf("0.00") }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.agenci_runtime.tytul"),
                style = MaterialTheme.typography.titleLarge)
            tr(language, "karta.agenci_runtime.linie").lines()
                .forEach { Text(it) }
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                A11yOutlinedButton(onClick = { if (steps > 1) steps-- }) {
                    Text("-")
                }
                Text(tr(language, "karta.wspolne.limit_krokow", "liczba" to steps),
                    modifier = Modifier.padding(top = 10.dp))
                A11yOutlinedButton(onClick = { steps++ }) { Text("+") }
            }
            ChoiceRow(language, tr(language, "karta.agenci_runtime.prog"),
                listOf("0.00", "0.10", "1.00"), confirmOver) {
                confirmOver = it
            }
            Text(tr(language, "karta.agenci_runtime.stopka"))
        }
    }
}

@Composable
private fun BrowserAgentCard(language: String) {
    // Wlasny agent przegladarki (chatcore/browser_agent.py, zamiennik
    // browser-use): kontrakt krokow goto/click/type/extract/submit/
    // pay/send, limity krokow/kosztu, allowlista domen, zgoda
    // czlowieka przed akcja platna/wysylka (fail-closed), mock strony.
    var steps by remember { mutableStateOf(20) }
    var confirmPaid by remember { mutableStateOf(false) }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.przegladarka.tytul"),
                style = MaterialTheme.typography.titleLarge)
            tr(language, "karta.przegladarka.linie").lines()
                .forEach { Text(it) }
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                A11yOutlinedButton(onClick = { if (steps > 1) steps-- }) {
                    Text("-")
                }
                Text(tr(language, "karta.wspolne.limit_krokow", "liczba" to steps),
                    modifier = Modifier.padding(top = 10.dp))
                A11yOutlinedButton(onClick = { steps++ }) { Text("+") }
            }
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                A11yOutlinedButton(onClick = { confirmPaid = !confirmPaid }) {
                    Text(tr(language, if (confirmPaid)
                        "karta.przegladarka.zgoda_tak"
                        else "karta.przegladarka.zgoda_nie"))
                }
            }
            Text(tr(language, "karta.przegladarka.stopka"))
        }
    }
}

@Composable
private fun WorkflowCard(language: String) {
    // Wlasny silnik workflow (chatcore/workflow.py, zamiennik
    // dify/Flowise): wezly task/condition, bezpieczne warunki bez
    // eval, retry handlerow, dziennik przebiegu, limit krokow.
    var retries by remember { mutableStateOf(2) }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.workflow.tytul"),
                style = MaterialTheme.typography.titleLarge)
            tr(language, "karta.workflow.linie").lines()
                .forEach { Text(it) }
            Row(modifier = Modifier.padding(vertical = 4.dp)) {
                A11yOutlinedButton(onClick = { if (retries > 0) retries-- }) {
                    Text("-")
                }
                Text(tr(language, "karta.wspolne.retry", "liczba" to retries),
                    modifier = Modifier.padding(top = 10.dp))
                A11yOutlinedButton(onClick = { retries++ }) { Text("+") }
            }
            Text(tr(language, "karta.workflow.stopka"))
        }
    }
}

@Composable
private fun AgentsCard(language: String) {
    // Punkt 3 planu MVP: warstwa rol agentow (gamebuilder/agents/).
    // Na urzadzeniu dziala na razie kontrakt + mock deterministyczny;
    // prawdziwy model GGUF (llama.cpp, mmap, SHA-256) dochodzi po
    // wyborze wag przez uzytkownika — bez pobierania czegokolwiek.
    val roles = tr(language, "karta.agenci_llm.role").lines()
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.agenci_llm.tytul"), style = MaterialTheme.typography.titleLarge)
            Text(tr(language, "karta.agenci_llm.petla"))
            roles.forEach { Text("- $it") }
            Text(tr(language, "karta.agenci_llm.stopka"))
        }
    }
}

@Composable
private fun ChoiceRow(
    language: String,
    label: String,
    options: List<String>,
    selected: String,
    onSelect: (String) -> Unit
) {
    Text(label, style = MaterialTheme.typography.titleSmall)
    Row(modifier = Modifier.padding(vertical = 4.dp)) {
        options.forEach { option ->
            if (option == selected) {
                A11yButton(onClick = { onSelect(option) },
                    modifier = Modifier.padding(end = 6.dp),
                    contentDescription = tr(language, "a11y.wybor_wybrany",
                        "nazwa" to label, "opcja" to option)) {
                    Text(option) }
            } else {
                A11yOutlinedButton(onClick = { onSelect(option) },
                    modifier = Modifier.padding(end = 6.dp)) { Text(option) }
            }
        }
    }
}

@Composable
private fun WizardCard(language: String) {
    // Punkt 4 planu MVP: Kreator Gier (gamebuilder/wizard.py).
    // Wybor archetypu/stylu/tieru generuje szkielet JSON IR na
    // placeholderach (0 zl), przechodzacy walidator i walidatory QD
    // (DAG narracji, QTE fail-forward, budzety assetow). Na urzadzeniu
    // pokazujemy podsumowanie; pelny generator dziala w Pythonie,
    // port do Kotlin dochodzi z edytorem no-code (punkt 5).
    var archetype by remember { mutableStateOf("narrative") }
    var style by remember { mutableStateOf("noir") }
    var tier by remember { mutableStateOf("tier1_2d") }
    val scenes = mapOf(
        "runner" to tr(language, "karta.kreator.sceny_runner"),
        "platformer2d" to tr(language, "karta.kreator.sceny_platformer"),
        "puzzle" to tr(language, "karta.kreator.sceny_puzzle"),
        "narrative" to tr(language, "karta.kreator.sceny_narrative")
    )
    val budget = mapOf(
        "tier1_2d" to 25, "tier2_3d" to 50, "tier3_aa" to 100, "tier4_aaa" to 150
    )
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.kreator.tytul"), style = MaterialTheme.typography.titleLarge)
            Text(tr(language, "karta.kreator.podtytul"))
            ChoiceRow(language, tr(language, "karta.kreator.archetyp"),
                listOf("runner", "platformer2d", "puzzle", "narrative"),
                archetype) { archetype = it }
            ChoiceRow(language, tr(language, "karta.kreator.styl"),
                listOf("noir", "jasny", "retro", "minimal"),
                style) { style = it }
            ChoiceRow(language, tr(language, "karta.kreator.tier"),
                listOf("tier1_2d", "tier2_3d", "tier3_aa", "tier4_aaa"),
                tier) { tier = it }
            Text(tr(language, "karta.kreator.sceny", "sceny" to (scenes[archetype] ?: "")))
            Text(tr(language, "karta.kreator.budzet", "mb" to (budget[tier] ?: 0)))
            Text(tr(language, "karta.kreator.stopka"))
            Text(
                "{\"ir_version\":\"1.0\",\"project\":{\"archetype\":\"$archetype\"," +
                    "\"style\":\"$style\",\"tier\":\"$tier\"},\"start_scene\":\"menu\"}",
                fontFamily = FontFamily.Monospace,
                style = MaterialTheme.typography.bodySmall,
                modifier = Modifier.padding(top = 8.dp)
            )
        }
    }
}


// Punkt 6 planu MVP: Sandbox Preview — grywalny podglad JSON IR
// w aplikacji (interpreter deklaratywnych danych, zgodny z zakazem
// DCL Google Play; docelowo te sama role przejmuje osadzony Godot).
// Semantyka jak gamebuilder/preview.py: sceny, wybory z warunkami,
// zmienne i efekty set, QTE fail-forward. Bramka Play AI policy:
// oznaczenie tresci AI + zglaszanie w aplikacji (gamebuilder/policy.py).
private fun evalCondition(cond: String?, vars: Map<String, Any>): Boolean {
    if (cond.isNullOrBlank()) return true
    val m = Regex("""^([a-z][a-z0-9_]*)\s*(==|!=|>=|<=|>|<)\s*(.+)$""")
        .matchEntire(cond.trim()) ?: return false
    val (name, op, raw) = m.destructured
    val left = vars[name] ?: return false
    val right: Any = when (raw.trim()) {
        "true" -> true; "false" -> false
        else -> raw.trim().toIntOrNull() ?: raw.trim().trim('"')
    }
    return when (op) {
        "==" -> left.toString() == right.toString()
        "!=" -> left.toString() != right.toString()
        ">=" -> (left as? Number)?.toDouble()?.let {
            it >= (right as Number).toDouble() } ?: false
        "<=" -> (left as? Number)?.toDouble()?.let {
            it <= (right as Number).toDouble() } ?: false
        ">" -> (left as? Number)?.toDouble()?.let {
            it > (right as Number).toDouble() } ?: false
        else -> (left as? Number)?.toDouble()?.let {
            it < (right as Number).toDouble() } ?: false
    }
}

@Composable
private fun PreviewCard(language: String, rawJson: String) {
    val root = remember { JSONObject(rawJson) }
    val scenes = remember {
        val arr = root.getJSONArray("scenes")
        (0 until arr.length()).associate {
            val sc = arr.getJSONObject(it); sc.getString("id") to sc
        }
    }
    val qteScenes = remember {
        val logic = root.optJSONArray("logic_nodes")
        val qteIds = mutableSetOf<String>()
        if (logic != null) for (i in 0 until logic.length()) {
            val n = logic.getJSONObject(i)
            if (n.getString("kind") == "qte") qteIds += n.getString("id")
        }
        scenes.filterValues { sc ->
            val refs = sc.optJSONArray("logic")
            refs != null && (0 until refs.length()).any {
                refs.getString(it) in qteIds }
        }.keys
    }
    val initialVars = remember {
        val vars = mutableMapOf<String, Any>()
        val arr = root.optJSONArray("variables")
        if (arr != null) for (i in 0 until arr.length()) {
            val v = arr.getJSONObject(i)
            vars[v.getString("id")] = v.get("initial")
        }
        vars.toMap()
    }
    var sceneId by remember { mutableStateOf(root.getString("start_scene")) }
    var vars by remember { mutableStateOf(initialVars) }
    var reported by remember { mutableStateOf(false) }
    val scene = scenes[sceneId]
    fun applySet(obj: JSONObject?) {
        if (obj == null) return
        val next = vars.toMutableMap()
        obj.keys().forEach { key ->
            val value = obj.get(key)
            next[key] = when {
                value is JSONObject && value.has("add") ->
                    ((next[key] as? Number)?.toInt() ?: 0) + value.getInt("add")
                value is JSONObject && value.optBoolean("toggle") ->
                    !(next[key] as? Boolean ?: false)
                else -> value
            }
        }
        vars = next
    }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.podglad.tytul"),
                style = MaterialTheme.typography.titleLarge)
            Text(tr(language, "karta.podglad.ai"),
                style = MaterialTheme.typography.bodySmall)
            if (scene == null) {
                Text(tr(language, "karta.podglad.brak_sceny", "id" to sceneId))
            } else {
                Text("${scene.getString("title")} (${scene.getString("kind")})",
                    style = MaterialTheme.typography.titleMedium)
                scene.optString("description").takeIf { it.isNotEmpty() }
                    ?.let { Text(it) }
                Text(tr(language, "karta.podglad.zmienne", "wartosci" to
                    vars.entries.joinToString { "${it.key}=${it.value}" }),
                    style = MaterialTheme.typography.bodySmall)
                if (scene.getString("kind") == "ending") {
                    Text(tr(language, "karta.podglad.zakonczenie"))
                } else {
                    val choices = scene.optJSONArray("choices")
                    if (choices != null) for (i in 0 until choices.length()) {
                        val c = choices.getJSONObject(i)
                        if (!c.optBoolean("invisible") &&
                            evalCondition(c.optString("condition")
                                .takeIf { it.isNotEmpty() }, vars)) {
                            A11yButton(onClick = {
                                applySet(c.optJSONObject("set"))
                                sceneId = c.getString("target")
                                scenes[sceneId]?.let {
                                    applySet(it.optJSONObject("set")) }
                            }, modifier = Modifier.padding(vertical = 2.dp)) {
                                Text(c.getString("label"))
                            }
                        }
                    }
                    if (sceneId in qteScenes) {
                        Row {
                            A11yButton(onClick = {
                                sceneId = scene.optString("next", sceneId)
                            }, modifier = Modifier.padding(end = 6.dp)) {
                                Text(tr(language, "karta.podglad.qte_sukces"))
                            }
                            A11yOutlinedButton(onClick = {
                                sceneId = scene.optString(
                                    "fail_forward", sceneId)
                            }) { Text(tr(language, "karta.podglad.qte_porazka")) }
                        }
                    } else if (scene.has("next")) {
                        A11yButton(onClick = { sceneId = scene.getString("next") }) {
                            Text(tr(language, "akcja.dalej"))
                        }
                    }
                }
                Row(modifier = Modifier.padding(top = 8.dp)) {
                    A11yOutlinedButton(onClick = {
                        sceneId = root.getString("start_scene")
                        vars = initialVars
                    }, modifier = Modifier.padding(end = 6.dp)) {
                        Text(tr(language, "akcja.od_nowa"))
                    }
                    A11yOutlinedButton(onClick = { reported = true }) {
                        Text(tr(language, "akcja.zglos"))
                    }
                }
                if (reported) Text(
                    tr(language, "karta.podglad.zgloszono"))
            }
        }
    }
}

@Composable
private fun AppBuilderCard(language: String) {
    // App Builder (appbuilder/): Kreator Aplikacji analogiczny do
    // Kreatora Gier. Archetyp -> JSON IR aplikacji (ekrany, nawigacja,
    // formularze, dane, uprawnienia minimalne, AI policy) -> eksport
    // Kotlin/Compose i paczka offline .oxa. Integracja wszystkich
    // 235 repozytoriow: docs/INTEGRACJA-WSZYSTKICH.md.
    val archetypes = listOf(
        "lista-detail", "formularz", "dashboard", "czat", "sklep",
        "galeria-foto"
    )
    val screens = mapOf(
        "lista-detail" to tr(language, "karta.appbuilder.ekrany_lista"),
        "formularz" to tr(language, "karta.appbuilder.ekrany_formularz"),
        "dashboard" to tr(language, "karta.appbuilder.ekrany_dashboard"),
        "czat" to tr(language, "karta.appbuilder.ekrany_czat"),
        "sklep" to tr(language, "karta.appbuilder.ekrany_sklep"),
        "galeria-foto" to tr(language, "karta.appbuilder.ekrany_galeria")
    )
    var archetype by remember { mutableStateOf(archetypes[0]) }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.appbuilder.tytul"), style = MaterialTheme.typography.titleLarge)
            Text(tr(language, "karta.appbuilder.podtytul"))
            ChoiceRow(language, tr(language, "karta.appbuilder.archetyp"), archetypes, archetype) {
                archetype = it
            }
            Text(tr(language, "karta.appbuilder.ekrany", "ekrany" to (screens[archetype] ?: "")))
            Text(
                tr(language, "karta.appbuilder.stopka"),
                style = MaterialTheme.typography.bodySmall
            )
        }
    }
}

@Composable
private fun ChatCard(language: String) {
    // Czat lokalny (rdzen): kontrakt ModelEngine jak chatcore/contracts.py.
    // Domyslnie mock deterministyczny; prawdziwy silnik llama.cpp JNI
    // (commit f7b4d5d) wlaczy sie po intake wag GGUF (SHA-256 w katalogu)
    // i buildzie natywnym — patrz NATIVE-LLAMA.md. Fail-closed: bez
    // modelu nie udajemy odpowiedzi.
    val engine = remember { MockModelEngine() }
    val native = remember { LlamaCppModelEngine(null, null) }
    var history by remember { mutableStateOf(listOf<Pair<String, String>>()) }
    var input by remember { mutableStateOf("") }
    Card(modifier = Modifier.padding(vertical = 8.dp)) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(tr(language, "karta.czat.tytul"), style = MaterialTheme.typography.titleLarge)
            Text(tr(language, "karta.czat.silnik",
                "silnik" to engine.name,
                "stan" to (native.modelStatus()["state"] ?: "")))
            history.forEach { (role, text) ->
                Text("${if (role == "user") tr(language, "karta.czat.ty") else "Chat+"}: $text")
            }
            OutlinedTextField(
                value = input,
                onValueChange = { input = it },
                label = { Text(tr(language, "karta.czat.wiadomosc")) },
                modifier = Modifier.semantics {
                    contentDescription =
                        tr(language, "a11y.wiadomosc") })
            A11yButton(onClick = {
                val text = input.trim()
                if (text.isNotEmpty()) {
                    val answer = engine.generate(buildChatPrompt(history, text))
                    history = history + ("user" to text) + ("assistant" to answer)
                    input = ""
                }
            }) { Text(tr(language, "akcja.wyslij")) }
        }
    }
}
