# Architektura maksymalna platformy no-code na Androida — konkurencja dla Buildbox (Unity 6 / Unreal Engine 5.9)

Data: 2026-12-30. Dokument źródłowy przesłany przez Andrzeja, rozpisany
strukturalnie. Liczby, daty, ceny i twierdzenia licencyjne poniżej są
twierdzeniami dokumentu, nie zweryfikowanymi faktami — przed decyzją
biznesową wymagają sprawdzenia u źródła (zwłaszcza EULA UE 5.9).

## Teza dokumentu

Porzucić desktopową nakładkę na edytor Unity („Total Conversion
Plugin") na rzecz natywnej aplikacji Android o architekturze
trójwarstwowej:

1. **Klient autorski** — Kotlin/Jetpack Compose, tryb desktopowy
   Android 16 / Samsung DeX.
2. **Lokalny interpreter podglądu na żywo** — zgodny z polityką
   Google Play (wyjątek dla kodu interpretowanego).
3. **Dwusilnikowy potok kompilacji Cloud Forge** — eksport edytowalnych
   projektów i podpisanych paczek AAB dla Unity 6 lub Unreal Engine 5.9.

Spoiwo: otwarty, niezależny od silnika format pośredni **JSON IR**
(brak vendor lock-in, test bez kompilacji). AI lokalne bezkosztowe
(Gemini Nano / AICore / LiteRT) + chmurowe generowanie modeli 3D
i dźwięku. Model komercyjny na start: **BYOL** (Bring-Your-Own-License)
— kompilacja w kontenerach przypisanych do licencji/repozytoriów twórcy.

## 1. Pozycjonowanie rynkowe (wg dokumentu, grudzień 2026)

| Platforma | Atuty | Luki | Przewaga koncepcji „Android Max" |
|---|---|---|---|
| Bazowy projekt (desktop Unity plugin) | Bezpieczny model Asset Store, Unity Personal | Wymaga PC i Unity Hub, brak telefonu, brak UE | Natywny Android bez PC, DeX, podwójny eksport, podgląd live |
| Buildbox / Buildbox World | Szybkie hyper-casual drag-and-drop, AI w Buildbox 4, monetyzacja | Edytor desktopowy, subskrypcje, zamknięty ekosystem, słabe 3D | Tworzenie + podgląd + eksport AAB z Androida, otwarty JSON IR |
| Godot 4 Android Editor | MIT, 0% tantiem, natywny edytor Android, device mirroring (4.6), buildy Gradle (4.7) | Brak skryptowania wizualnego (usunięte w 4.0), słabsze SDK reklam hyper-casual | Prawdziwe no-code (Mind Map + węzły), logika z Gemini Nano, mediacja AppLovin MAX/AdMob + UMP |
| GDevelop / Construct 3 | Niski próg wejścia, 2D, GDevelop MIT, darmowy eksport Android, lobby multiplayer | Sufit wydajności JS/WebGL, wczesne 3D, brak konsol | Natywny eksport C#/IL2CPP (Unity 6) i C++ (UE 5.9), ADPF, DOTS, ścieżka konsolowa |
| Julian's Editor (Builda) | Tworzenie 2D na telefonie, bloczki, społeczność | Zamknięta publikacja, brak kodu źródłowego, tylko proste 2D | Własne AAB na Play, eksport projektu źródłowego Unity/Unreal |
| Struckd | Proste 3D drag-and-drop na Androidzie | Ograniczona kustomizacja i AI, niepewny rozwój | Render Unity URP / UE 5.9, przejście no-code → C#/C++ |

Wniosek dokumentu: żadne narzędzie nie łączy jednocześnie no-code
2D/3D na urządzeniu mobilnym, lokalnego podglądu bez kompilacji,
natywnej monetyzacji pod Google Play i eksportu do pełnego projektu
Unity 6 / UE 5.9.

## 2. Licencje i zgodność z Google Play (twierdzenia dokumentu)

### Unreal Engine 5.9 EULA (wg dokumentu: 10 grudnia 2026)

- Publiczna dystrybucja zmodyfikowanego kodu źródłowego silnika
  dozwolona, z kopią EULA, bez dodatkowych restrykcji i z oznaczeniem
  „independently maintained modified fork of Unreal Engine";
  modyfikacje zostają pod EULA (nie MIT/GPL), Epic dostaje licencję
  na ich użycie.
- Próg zwolnienia z opłat za stanowiska: 10 mln USD przychodu rocznego
  (firma + grupa, z zaliczkami i finansowaniem).
- Agenci AI: jedno stanowisko na osobę, agenci działający dla
  uprawnionego użytkownika bez osobnych licencji, odpowiedzialność
  po stronie użytkownika; aktualizacja EULA nr 22 (30.10.2026) usuwa
  ograniczenia Sekcji 6(e) dot. technologii jako wejścia GenAI.
- Tantiemy bez zmian: 5% po przekroczeniu 1 mln USD skumulowanego
  przychodu brutto na produkt (3,5% w programach redukcji Epic).
- **Sekcja 18 (hosted platforms)**: odrębne zasady, gdy osoby trzecie
  tworzą/uruchamiają produkty na serwerach operatora; pełny tekst
  niedostępny w streszczeniach — przed SaaS konieczna opinia prawna.

### Unity 6

| Plan | Próg (12 mies.) | Koszt |
|---|---|---|
| Personal | do 200 000 USD (przychód + finansowanie) | 0 USD, ekran powitalny opcjonalny |
| Pro | 200 001–24 999 999 USD | 2 310 USD/rok lub 210 USD/mies. za stanowisko |
| Enterprise | od 25 000 000 USD | wycena indywidualna |

- Brak tantiem od sprzedaży gier (Runtime Fee anulowana 09.2024).
- Unity Editor Software Terms zabraniają narzędzi opakowujących runtime
  dla nieobsługiwanych platform i omijania licencji użytkownika
  końcowego — wyklucza ukryty edytor Unity w APK i współdzielenie
  jednej licencji SaaS. Bezpieczne: eksport JSON IR do projektu Unity
  + CI użytkownika (GitHub Actions z jego kontem) albo Unity DevOps /
  Build Automation.

### Google Play (koniec 2026)

- **Zakaz dynamicznego ładowania kodu natywnego (DCL)**: nie wolno
  pobierać i uruchamiać DEX/.so spoza sklepu; wyjątek dla kodu
  interpretowanego (JS w WebView, deklaratywne struktury
  interpretowane przez wbudowany silnik). Podgląd live = interpreter
  deklaratywnego JSON IR.
- Od 31.08.2026 nowe aplikacje i aktualizacje: target API 36
  (Android 16), istniejące min. API 35; Edge-to-Edge, deklaracje
  Foreground Service Types (dataSync tylko przy Play Asset Delivery),
  strony pamięci 16 KB.
- Billing Library 7 wygasła 31.08.2026, wersja 8 wygaśnie 31.08.2027;
  zalecana od razu **Billing Library 9** (wsparcie do 31.08.2028),
  weryfikacja zakupów po stronie serwera (Play Developer API + RTDN),
  PendingPurchasesParams dla produktów jednorazowych.
- Weryfikacja tożsamości deweloperów od 30.09.2026 (start: Brazylia,
  Indonezja, Singapur, Tajlandia; globalnie 2027), rejestracja nazw
  pakietów także poza Play.
- Nowe konta indywidualne: 14-dniowe zamknięte testy przed produkcją
  (min. 12 testerów wg nowszych analiz).
- Google Play Instant Apps wyłączone 12.2025 — zamiennik: deep linki,
  fallback webowy, moduły dynamic-feature.

## 3. Architektura trójwarstwowa

### Warstwa 1: klient autorski (Kotlin/Compose)

- Tryby: **Pocket Mode** (smartfon, kciuk, gesty), **Studio Tablet
  Mode** (składaki/tablety, wielopanelowy), **Desktop Workstation
  Mode** (monitor, mysz, klawiatura, pływające okna; Android 16
  desktop/DeX).
- UX z Buildboxa, własna implementacja: **Mind Map 2.0** (graf
  przepływu scen), **Smart Assets 2.0** (przeciąganie assetów
  z automatyczną fizyką i logiką), płótno wektorowe 60/120 Hz.
- **Kreator Gier (Game Wizard)**: archetyp (Runner, Platformer 2D,
  Shooter 3D, Puzzle) + styl wizualny na start.
- Cały projekt (hierarchia scen, Mind Map, węzły logiczne, fizyka,
  ekonomia sklepu, rozmieszczenie reklam) jako otwarty, wersjonowany
  **JSON IR** + zasoby (PNG/WebP, glTF 2.0, WAV/OGG); synchronizacja
  przez Git, eksport do Unity 6 albo UE 5.9.
- Dystrybucja klienta: Google Play, opcjonalnie Galaxy Store,
  AppGallery, itch.io (Amazon Appstore tylko Fire OS od 2025).

### Warstwa 2: Sandbox Preview Runtime

- Wbudowany, prekompilowany silnik podglądu JSON IR (2D i 3D) +
  piaskownicowy interpreter logiki w wyjątku DCL; zmiana węzła fizyki
  testowana natychmiast, bez kompilacji IL2CPP/C++.
- Izolacja projektów/szablonów społeczności: osobny katalog, bez
  wrażliwych uprawnień.
- Udostępnianie prototypu: deep link / kod QR → uruchomienie
  w sandboxie u innego użytkownika aplikacji (efekt Buildbox World).

### Warstwa 3: Dual-Engine Cloud Forge (BYOL)

- **Ścieżka A — Unity 6** (domyślna: 2D, hyper-casual, zasięg):
  projekt URP (lub lekki Built-in), czyste C#, SpriteAtlasy, Unity
  Adaptive Performance, DOTS/ECS + Burst pod węzłami masowymi.
- **Ścieżka B — Unreal Engine 5.9** (3D premium): projekt na
  publicznie oznaczonym niezależnym forku UE 5.9; węzły → Macro
  Libraries Blueprintów („Kismet 2.0") i klasy C++ z HideCategories;
  automatyczny Project Stripping (shadery, pluginy, assety).
- Kompilacja **BYOL**: użytkownik łączy własne konto GitHub (darmowy
  limit lub własne runnery) albo Unity Build Automation; klient
  wysyła commit (JSON IR + zasoby), workflow Docker (obrazy
  Unity/GameCI) buduje, podpisuje i zwraca .aab + projekt źródłowy.
  Minimalizuje ryzyko licencji Unity i wyłącza aplikację spod
  Sekcji 18 UE EULA.

## 4. Wydajność: ADPF, termika, rozmiar paczki

- **ADPF**: Performance Hint Sessions (reportActualWorkDuration vs
  cel, np. 16,6 ms dla 60 FPS), Power Efficiency Mode (Android 15+)
  dla wątków tła.
- **Thermal API**: getThermalHeadroom() maks. raz na 10 s z jednego
  wątku (częściej zwraca NaN), pomijanie przy 0/NaN; ≥0,85
  ostrzeżenie, ≥0,95 redukcja detali, >1,0 natychmiastowa redukcja
  obciążenia. Dokument powołuje się na demo Arm SteelArms (~57%
  poprawy klatkażu) i blog MediaTek/Google Dimensity 9400 (−17%
  jitter, −6% energii) — twierdzenia dostawców, nie pomiary własne.
- Profil „Ultra/Ray-Traced" UE 5.9 tylko dla flagowców 2026
  (Snapdragon 8 Elite, Dimensity 9500 / Mali-G1 Ultra); budżetowe
  urządzenia na lekkich potokach rastrowych.
- **Rozmiar AAB**: podział architektur (użytkownik pobiera głównie
  ARM64); historyczne pomiary Unity 2019.3.3f1: pusty projekt
  17–18 MB, po optymalizacji ~5,7–6 MB (Built-in) / 11,2 MB (URP);
  brak świeżych benchmarków Unity 6. Cel dokumentu: proste gry 2D
  poniżej 15 MB.

## 5. AI hybrydowe

### Lokalne (koszt krańcowy 0, offline)

- **Gemini Nano** przez Android AICore / ML Kit GenAI: modele
  zarządzane przez system (nie powiększają APK), Private Compute
  Core, function calling (nano-v4) i Agent API do zamiany poleceń
  głosowych/tekstowych na operacje JSON IR; generacje nano-v2/v3/v4
  na wybranych urządzeniach (Pixel, Galaxy, OnePlus, Xiaomi wg listy
  dokumentu).
- **Lokalny RAG**: EmbeddingGemma 2 przez LiteRT-LM (~8,3 ms
  osadzenia na TPU Pixel 11 Pro wg Google).
- **LiteRT** zamiast NNAPI: INT8 ~−75% rozmiaru vs FP32, ~15 ms
  inferencji na NPU (klasa MobileNet).
- Zabezpieczenia: rozgrzewanie modelu przy starcie (zimne wywołanie
  do minuty), fallback chmurowy przy UNAVAILABLE/BUSY, zakaz zadań
  deterministycznych (liczenie znaków, matematyka) dla modeli sub-4B.

### Chmurowe assety 3D/audio (ceny katalogowe dokumentu)

| Dostawca | Cena jednostkowa | Ryzyko | Zastosowanie |
|---|---|---|---|
| Tripo3D API (H3.5) | 0,40 USD/model (0,30 geometria + 0,10 tekstura; opcje HD/Parts/8K drożej) | plan płatny: licencja komercyjna, prywatne modele | „Zdjęcie → Smart Asset 3D" |
| Meshy API (7.5 via Runware) | 0,20–1,40 USD zależnie od profilu | plany płatne prywatne/komercyjne; free = CC BY 4.0 | low-poly hyper-casual |
| TRELLIS.2 | koszt własnego GPU | MIT, bez ograniczeń terytorialnych | self-hosted przy skali |
| Hunyuan 3D | ~0,375 USD/model, limity równoległości | **wyłącza UE/UK/Koreę Płd.** | odrzucony dla PL/UE |
| ElevenLabs API | SFX 0,12 USD/min, muzyka 0,15 USD/min, STT 0,22 USD/godz. | licencja API komercyjnego | krótkie SFX (2 s ≈ 0,004 USD) |

Przykład dokumentu: prototyp 10 modeli 3D + 15 SFX po 2 s =
2,06–4,06 USD kosztów API przy zerowym koszcie lokalnego Gemini Nano.

## 6. Monetyzacja, prywatność, multiplayer

- **Mediacja „One-Click"**: AppLovin MAX + Google AdMob; węzły
  Show Interstitial / Show Rewarded Revive / Show Banner; eksport
  konfiguruje bidding i waterfall, generuje app-ads.txt i ostrzega
  o jego braku.
- **Google UMP SDK (CMP)**: zgody TCF v2 + Additional Consent przed
  inicjalizacją SDK reklam; flagi opt-out US; automatyczne wyłączenie
  AppLovin dla aplikacji dziecięcych.
- Szablony sklepu (skórki, waluta, Revive za reklamę) spięte
  z **Play Billing Library 9**.
- **Multiplayer Unity Gaming Services** (ścieżka Unity): Lobby,
  Matchmaking, Leaderboards, Friends w limitach fair use; Relay do
  3 GiB/CCU darmo (maks. 150 GiB/mies.), potem 0,09–0,16 USD/GiB;
  Distributed Authority do 6 000 godz. połączeń/mies. + 100 GiB
  egress darmo; Cloud Content Delivery 50 GB/mies. darmo.

## 7. Ekonomika Cloud Forge i model biznesowy

Koszt kompilacji AAB (ceny listowe dokumentu, jesień 2026):

| Runner | USD/min | Build 10 min (cache) | Build 25 min (pełny) |
|---|---|---|---|
| GitHub Actions 2-core Linux | 0,006 | 0,06 | 0,15 |
| GitHub Actions 4-core Linux | 0,012 | 0,12 | 0,30 |
| BuildPulse 4 vCPU | 0,008 | 0,08 | 0,20 |
| BuildPulse 16 vCPU | 0,032 | 0,32 | 0,80 |
| Unity Build Automation Linux | 0,06 | 0,60 | 1,50 |
| GitHub Actions macOS (iOS) | 0,062 | 0,62 | 1,55 |

Koszty ukryte self-hosted (bezczynność, NAT, egress, dyski,
administracja 3–5 godz./mies.) potwierdzają przewagę BYOL.

Model przychodów dokumentu:

1. **Core Freemium (0 USD)**: edytor, Sandbox Preview, projekty bez
   limitu, lokalne AI, eksport JSON IR / Unity 6 / UE 5.9.
2. **Pro Creator Unlock** (jednorazowo lub niska opłata roczna,
   Billing 9): węzły Monetyzacji 2.0, profil UE 5.9 Mobile
   Stripping, One-Click Cloud Forge.
3. **Kredyty AI Asset Forge** (pay-as-you-go): marża na Tripo3D /
   Meshy / ElevenLabs SFX.
4. **Partnerstwa lead-gen** sieci reklamowych.

## 8. Ryzyka (macierz dokumentu)

| Ryzyko | Poziom | Mitygacja |
|---|---|---|
| Naruszenie Sekcji 18 UE 5.9 EULA / Unity Terms | Krytyczne | BYOL; audyt prawny pełnego tekstu Sekcji 18 przed serwerami współdzielonymi |
| Odrzucenie przez Google Play (DCL) | Krytyczne | Podgląd wyłącznie deklaratywny JSON IR + prekompilowany silnik; zakaz pobierania .so/DEX |
| AI lokalne na tanich smartfonach | Wysokie | Wykrywanie klasy urządzenia, rozgrzewanie Gemini Nano, fallback chmurowy, brak zadań deterministycznych w LLM |
| Blokada przez stare SDK | Średnie | Audyt zależności eksportu: API 36, 16 KB, Billing 9, Data Safety |
| Wolny, chaotyczny edytor (jak RPG Maker Unite) | Wysokie | Natywny Kotlin/Compose, lazy loading, izolacja edytora od runtime silników |

## 9. Roadmapa dokumentu

1. **Faza 1 (mies. 1–3)**: klient Kotlin/Compose (telefon/tablet/
   DeX), specyfikacja JSON IR, Mind Map 2.0, Smart Assets, Sandbox
   Preview (DCL, API 36), zamknięte testy Play (14 dni).
2. **Faza 2 (mies. 4–6)**: eksporter Unity 6 (URP/Built-in, DOTS,
   SpriteAtlasy), ADPF/Thermal, AppLovin MAX + AdMob + UMP +
   Billing 9, BYOL Cloud Forge przez GitHub Actions.
3. **Faza 3 (mies. 7–9)**: Gemini Nano + RAG (EmbeddingGemma 2 /
   LiteRT-LM), chmurowe Tripo3D/Meshy/ElevenLabs SFX, deep linki/QR
   sandboxa, otwarte API węzłów.
4. **Faza 4 (mies. 10–12+)**: oznaczony fork UE 5.9 Mobile Lite,
   Project Stripping, profil ray tracing, szablony UGS multiplayer.
