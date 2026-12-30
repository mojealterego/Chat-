# Analiza rynku open source — najlepsze narzędzia (30.12.2026)

Zakres: nie tylko repozytoria mojealterego, ale cały rynek open source, w czterech
kategoriach: 1) profesjonalna edycja zdjęć typu Photoshop, 2) profesjonalne studio
video, 3) tworzenie natywnych aplikacji mobilnych, 4) tworzenie gier AAA.
Każda kategoria ma werdykt: 1 wybór główny + alternatywy, licencje zweryfikowane,
zgodność z zasadami Chat+ (kod niezgodny licencyjnie zastępujemy własną wersją;
narzędzia GPL używamy jako zewnętrzne aplikacje, nie embedujemy ich kodu do APK).

## 1. Profesjonalna edycja zdjęć typu Photoshop

**Werdykt: GIMP 3.2.8** (główne narzędzie retuszu/kompozycji) **+ darktable 5.8.0**
(obowiązkowy partner do RAW/katalogu). Zestaw darktable → TIFF → GIMP to kompletny
darmowy odpowiednik Lightroom + Photoshop. Alternatywy: Krita 5.3.5 (malowanie,
rysik, tablet Android) i PhotoCraft (przyszłościowy, MIT/Apache, jeszcze alpha).

Rozróżnienie: Photoshop-like (warstwy, maski, retusz) to GIMP/Krita; Lightroom-like
(RAW + katalog) to darktable/RawTherapee/ART/digiKam. Fotograf potrzebuje obu warstw.

| Program | Źródło | Licencja | Platformy | Stan XII 2026 | Mocne / słabe |
|---|---|---|---|---|---|
| **GIMP** | https://gitlab.gnome.org/GNOME/gimp | GPL-3.0-or-later | Win/macOS/Linux | 3.2.8 (02.11.2026); filtry niedestrukcyjne, Link Layers | + najbliższy Photoshopowi: warstwy, maski, PSD, Python 3. − PSD bez pełnych adjustment layers/CMYK, brak mobile |
| **darktable** | https://github.com/darktable-org/darktable | GPL-3.0 | Win/macOS/Linux | 5.8.0 (21.12.2026), MCP dla agentów AI | + najlepszy RAW + katalog, niedestrukcyjny, tethering. − nie edytor warstwowy, stroma nauka |
| **Krita** | https://invent.kde.org/graphics/krita | GPL-3.0-only | Win/macOS/Linux, Android beta (tablety) | 5.3.5 (25.11.2026) | + pędzle, rysik, animacja, PSD. − twórcy: nie zamiennik Photoshopa do retuszu |
| RawTherapee | https://github.com/RawTherapee/RawTherapee | GPL-3.0-or-later | Win/macOS/Linux | 5.13 (26.07.2026) | + głęboka kontrola RAW. − brak katalogu i warstw |
| ART | https://artraweditor.github.io/ | GPL-3.0 | Win/macOS/Linux | 1.26.12 (12.12.2026) | + silnik RawTherapee prościej. − mała społeczność |
| digiKam | KDE Invent | GPL-2.0-or-later | Win/macOS/Linux | 9.2.0 (29.11.2026) | + zarządzanie biblioteką, metadane. − edytor pomocniczy |
| Pinta | PintaProject/Pinta | MIT | Win/macOS/Linux/BSD | 3.1.2 (02.04.2026) | + prosty, permisywna licencja. − za słaby profesjonalnie |
| PhotoCraft | https://github.com/storytold/photocraft | MIT OR Apache-2.0 | Win/macOS/Linux/WASM | alpha v0.25 (28.12.2026) | + Photoshop-shaped, PSD round-trip, MCP. − alpha, nie do produkcji |
| Photopea | — | **proprietary, NIE OSS** | przeglądarka | aktywny | tylko awaryjnie, nie fundament |

Integracja z Chat+: nie embedować narzędzi GPL do APK; model to aplikacje zewnętrzne
+ wymiana plików (TIFF/PSD/XCF, XMP). Najciekawsza integracja AI: darktable 5.8 MCP —
lokalny model Chat+ steruje wywoływaniem RAW, człowiek zatwierdza. Do reuse kodu
w przyszłości: PhotoCraft (MIT/Apache) i Pinta (MIT). Android: tylko Krita (beta, tablety).

Źródła: https://www.gimp.org/downloads/ , https://www.darktable.org/news/ ,
https://krita.org/en/posts/2026/krita-5.3.5-released/ , https://github.com/darktable-org/darktable

## 2. Profesjonalne studio video

**Werdykt: Shotcut** (główny montaż; stabilny 26.11.15, alfa 27.1 z Coproducerem AI —
lokalny llama.cpp/GGUF i serwer MCP — testować na kopiach). **Alternatywa 1: Kdenlive
26.12** — najlepszy stabilny profesjonalny NLE OSS (multicam, napisy STT, OTIO).
**Alternatywa 2: Blender 5.x VSE + Compositor** — efekty, 3D, kolor ACES/HDR.
Uzupełnienie studia: OBS Studio (nagrywanie/streaming) + LosslessCut (selekcja bez
re-encode). DaVinci Resolve to benchmark koloru, ale proprietary — nie fundament OSS.

| Narzędzie | Źródło | Licencja | Platformy | Stan XII 2026 | Mocne / słabe |
|---|---|---|---|---|---|
| **Shotcut** | https://github.com/mltframework/shotcut | GPL-3.0 | Win/macOS/Linux | 26.11.15; 27.1 alpha 27.12.2026 | + HDR/10-bit, LUT, scope'y, AI Coproducer+MCP. − słabszy multicam/STT, AI w alfie |
| **Kdenlive** | KDE Invent, kdenlive.org | GPL-3.0-only (komponenty też LGPL/MIT) | Linux/Win/macOS | 26.12.0 (XII 2026) | + multicam, nested, proxy, STT, OTIO, tracking. − brak MCP/GGUF, złożone UI |
| **Blender VSE** | blender.org | GPL-2.0-or-later / całość GPL-3.0 | Win/macOS/Linux | 5.3.1 (XII 2026) | + compositor na stripie, ACES/HDR, 3D, Python. − gorszy jako czysty NLE |
| Natron | https://github.com/NatronGitHub/Natron | GPL-2.0-or-later | Linux/macOS/Win | stabilne 2.5.0 (2022) | + node compositing OpenFX. − nie NLE, wolne wydania |
| OpenShot | openshot.org | GPL-3.0-or-later | Win/macOS/Linux | 4.3.0 (XII 2026) | + prosty start. − za mało funkcji pro |
| Flowblade | Flathub | GPL-3.0-or-later | tylko Linux | 2.24.2 (05.2026) | + lekki, szybki. − brak Win/macOS |
| Pitivi / Olive | GNOME / olive-editor | LGPL / GPL-3.0 | Linux / multi | uśpione / alpha | nie budować na nich studia |
| LosslessCut | https://github.com/mifi/lossless-cut | GPL-2.0 | Win/macOS/Linux | 3.70.2 (10.2026) | + cięcie bez re-encode. − nie pełny NLE |
| OBS Studio | https://github.com/obsproject/obs-studio | GPL-2.0-or-later | Win/macOS/Linux | 33.0.3 (XI 2026) | + nagrywanie/stream, obs-websocket. − nie edytor |
| DaVinci Resolve | Blackmagic | **proprietary** | Win/macOS/Linux/iPad | 21.2 (XI 2026) | + najlepszy kolor/Fusion. − limity Free, zamknięty |

Integracja z Chat+: ten sam model GGUF przez llama-server na desktopie; Chat+ jako
klient MCP Shotcuta wymaga bezpiecznego mostu (MCP słucha tylko na 127.0.0.1 — nie
wystawiać publicznie). Chat+ generuje plan filmu, napisy SRT, listy cięć, skrypty
QML/Python/FFmpeg, steruje OBS przez LAN po uwierzytelnieniu; render i publikacja
zawsze za zatwierdzeniem człowieka.

Źródła: https://github.com/mltframework/shotcut/releases , https://www.shotcut.org/blog/ ,
https://www.blender.org/download/releases/5-0/ , https://github.com/obsproject/obs-websocket

## 3. Tworzenie natywnych aplikacji mobilnych

**Werdykt: Kotlin Multiplatform + Compose Multiplatform** (Apache-2.0) — naturalne
rozszerzenie obecnego stosu Kotlin/Jetpack Compose Chat+ i Gry dla Par, bez przepisywania.
Android/iOS/desktop Stable, web Beta. **Alternatywa 1: Flutter** (BSD-3) — najlepszy przy
przepisaniu od zera na wszystkie platformy. **Alternatywa 2: React Native + Expo** (MIT)
— najlepszy dla zespołu TypeScript/React i wspólnego kodu z webem.

| Framework | Źródło | Licencja | Platformy | Stan XII 2026 | Ocena |
|---|---|---|---|---|---|
| **KMP + Compose MP** | https://github.com/JetBrains/compose-multiplatform | Apache-2.0 | Android/iOS/desktop/web-beta | KMP stable 2023, iOS stable 2025 | + reuse kodu Kotlin, natywny dostęp expect/actual (CameraX, WebRTC, BLE, billing). − mniejszy ekosystem, iOS wymaga Maca |
| Flutter | https://github.com/flutter/flutter | BSD-3-Clause | Android/iOS/web/desktop | 3.50.x, ~182k gwiazdek | + identyczne UI, hot reload. − przepisanie na Dart, UI nienatywne |
| React Native + Expo | Meta / Expo | MIT | Android/iOS/web | RN 0.89, Expo SDK 58 | + ekosystem, OTA. − przepisanie, zależność od npm |
| Natywny Kotlin + Swift | JetBrains/Apple | Apache-2.0 / SDK Apple nie w pełni OSS | Android / iOS osobno | — | najlepsza jakość, podwójna praca; KMP współdzieli logikę |
| .NET MAUI | Microsoft | MIT | Android/iOS/macOS/Win | MAUI 11 (2026) | dla zespołów C#, brak Linuxa |
| Capacitor/Ionic | Ionic | MIT | Android/iOS/web (WebView) | — | dobre do opakowania weba, słabe do gier/animacji |
| Tauri Mobile | tauri-apps | MIT/Apache-2.0 | Android/iOS/desktop (WebView+Rust) | Tauri 2 stable mobile 2024 | węższy ekosystem mobilny |
| NativeScript | OpenJS | Apache-2.0 | Android/iOS | 9.2 (XII 2026) | mała społeczność |
| Lynx | ByteDance | Apache-2.0 | Android/iOS/web | publiczny od 2025 | obserwować, nie budować głównej aplikacji |

Strategia: Chat+ i Gra dla Par zostają na Kotlin + Jetpack Compose; przy wejściu na iOS
wydzielić logikę i część UI do KMP, zachowując natywne WebRTC/BLE/billing/reklamy/kamerę.

Źródła: https://kotlinlang.org/docs/multiplatform/ , https://github.com/flutter/flutter ,
https://portalzine.de/the-best-open-source-mobile-development-platforms/

## 4. Tworzenie gier AAA

**Werdykt: Godot 4.8** (MIT, prawdziwe OSS, bez tantiem) — kompletny edytor, dojrzały
eksport Android, świetne UI/2D i dobre 3D; najwyższe prawdopodobieństwo dowiezienia
kompletnego APK. **Alternatywa 1: O3DE** (Apache-2.0/MIT) — najbliższy AAA 3D spośród
OSS, ale ciężki i ryzykowny produkcyjnie. **Alternatywa 2: Unreal Engine 5** — maksymalna
grafika AAA, ale source-available (nie OSS), 5% tantiem powyżej 1 mln USD.

Uczciwie: żaden silnik OSS nie dorównuje Unrealowi (Nanite/Lumen, MetaHuman, konsole,
rynek assetów). „AAA" to budżet, zespół, artyści, QA i marketing, nie sam silnik.
Na Androidzie ograniczeniem są temperatura, pamięć i GPU — efekty desktopowe zastępuje
wypiekane oświetlenie, LOD i optymalizacja.

| Silnik | Źródło | Licencja | Android | Stan XII 2026 | Ocena |
|---|---|---|---|---|---|
| **Godot** | https://github.com/godotengine/godot | MIT | tak | 4.8 stable (10.12.2026), ~123k gwiazdek | + edytor, GDScript/C#, UI/2D, mały rozmiar. − renderer Mobile uboższy, słabszy open-world |
| **O3DE** | o3de/o3de | Apache-2.0 lub MIT | tak | 26.05/26.10 (2026) | + Atom PBR, PhysX, terrain, XR. − ciężki build, mała społeczność |
| Stride | stride3d/stride | MIT | tak (Vulkan 1.3) | 4.4.4 (16.12.2026) | C#/.NET, dobry renderer, mały ekosystem |
| Bevy | bevyengine/bevy | MIT/Apache-2.0 | tak | 0.20.1, pre-1.0 | Rust ECS, brak edytora wizualnego |
| Wicked Engine | https://github.com/turanszkij/WickedEngine | MIT | **nie** | aktywny | mocna grafika desktop, brak Androida = odrzucić |
| Defold | defold/defold | source-available (nie czyste OSS) | tak | 1.14.2 (12.2026) | świetne 2D, 3D nie AAA |
| raylib | https://github.com/raysan5/raylib | zlib | tak | 6.0 (2026) | biblioteka, nie silnik |
| Unreal Engine 5 | Epic | **proprietary source-available**, 5% > 1 mln USD | tak | aktywny | najlepsza grafika AAA, ciężka produkcja mobilna |
| Flax Engine | Flax | **source-available EULA**, 4% > 250k USD/kwartał | tak | 1.13 (XI 2026) | polski silnik C++/C#, mała społeczność |
| Unity 6 | Unity | **proprietary subscription** | tak | aktywny | najlepszy ekosystem mobilny, nie OSS |
| CRYENGINE | Crytek | proprietary, 5% po 5k USD/rok | niepewny | SDK 5.7 LTS | słaby rozwój publiczny, zły wybór na Android |

Strategia: główny silnik Godot 4.8 (GDScript, renderer Mobile, LightmapGI, LOD, kompresja
tekstur); premium wygląd budować art direction, UI, animacją i dźwiękiem. O3DE tylko jako
osobny prototyp flagship z twardym testem APK/FPS/baterii. Unreal tylko po świadomej
rezygnacji z open source na rzecz fotorealizmu.

Źródła: https://github.com/godotengine/godot , https://docs.godotengine.org/en/latest/tutorials/rendering/renderers.html ,
https://github.com/turanszkij/WickedEngine , https://flaxengine.com/faq/

## Podsumowanie werdyktów

1. Zdjęcia: **GIMP + darktable** (Krita, PhotoCraft do obserwacji).
2. Video: **Shotcut** (Kdenlive, Blender; OBS + LosslessCut jako uzupełnienie).
3. Aplikacje mobilne: **Kotlin Multiplatform + Compose Multiplatform** (Flutter, React Native + Expo).
4. Gry AAA: **Godot 4.8** (O3DE; Unreal tylko bez wymogu OSS).

Zasada licencyjna Chat+: narzędzia GPL (GIMP, darktable, Shotcut, Kdenlive, Blender)
używamy jako zewnętrzne aplikacje z wymianą plików/MCP, nie embedujemy ich kodu do APK;
do reuse w kodzie nadają się licencje permisywne (MIT/Apache/BSD: Godot, KMP, Flutter,
PhotoCraft, Pinta).
