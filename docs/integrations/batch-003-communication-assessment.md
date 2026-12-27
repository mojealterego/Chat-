# Batch 003 — audyt komunikacji, numeracji i archiwalnych repozytoriów

## Zakres partii

Odczytano 10 przesłanych archiwów. Dwa są dokładnymi duplikatami poprzedniej partii (ten sam SHA-256): `ion-intl-tel-input-master.zip` i `dcache-master.zip`. Nie tworzymy ich kolejnych kopii w katalogu źródeł.

- 8 nowych, unikalnych archiwów.
- 5 716 wpisów ZIP i 5 300 plików regularnych.
- 260 652 432 bajty danych po rozpakowaniu.
- Wszystkie 10 przesłanych archiwów: ZIP CRC PASS.
- Żaden kod, APK, EXE, DLL, skrypt, bot ani instalator nie został uruchomiony.
- Oryginalne archiwa nie zostały zmodyfikowane.

Pełne rozmiary, liczby wpisów i SHA-256 są w `source-archives/archive-manifest.json`.

## Ocena poszczególnych archiwów

### 1. OnlineSimBot-main.zip

**Zawartość:** bot Telegram w Pythonie, który pobiera publicznie dostępne numery z OnlineSim, losuje numer, sprawdza jego profil Telegram i wyświetla ostatnie wiadomości ze współdzielonej skrzynki SMS. README opisuje również użycie proxychains/Tor w celu omijania filtrowania Telegrama.

**Wynik:** `QUARANTINED`. Nie integrować funkcji wyszukiwania publicznych numerów, odczytu współdzielonych inboxów ani dystrybucji cudzych kodów weryfikacyjnych. To tworzy ryzyko przejęcia kont, ujawnienia cudzych wiadomości i obchodzenia zabezpieczeń platform. Plik `src/token.txt` zawiera niepustą wartość o kształcie tokenu bota; wartość nie została skopiowana do raportów. Przed jakimkolwiek publicznym udostępnieniem oryginalnego ZIP należy zweryfikować tę wartość i zastąpić ją placeholderem w kopii dystrybucyjnej albo utrzymywać oryginał poza publicznym repozytorium.

**Bezpieczne wykorzystanie:** wyłącznie jako przykład interfejsu bota i obsługi stanów. Dla Chat+ tworzymy własny adapter SMS tylko dla numerów i kont, do których użytkownik ma legalny dostęp, z opt-in, audytem, retencją i ograniczeniami kosztów.

### 2. VirtualPhoneNumber-main.zip

**Zawartość:** README z listą serwisów udostępniających publiczne numery i współdzielone skrzynki SMS; brak implementacji klienta/providera. W archiwum jest plik licencji Apache-2.0.

**Wynik:** `REVIEWED_NO_CHANGE`. Nie dodawać katalogu publicznych skrzynek do Chat+ i nie traktować listy witryn jako zweryfikowanych dostawców. Można zachować jako źródło do analizy ryzyk i wzorzec oddzielenia numeru od konta użytkownika.

### 3. High-Delivery-Non-VoIP-Numbers-for-Telegram-WhatsApp-Google-OTP-main.zip

**Zawartość:** dwa pliki dokumentacyjne/marketingowe promujące numery przeznaczone do przechodzenia weryfikacji na Telegramie, WhatsAppie, Google i usługach finansowych. Archiwum nie zawiera rozpoznanej licencji ani implementacji kodu. Deklaracje dostawcy nie zostały niezależnie zweryfikowane.

**Wynik:** `QUARANTINED`. Nie integrować automatyzacji pozyskiwania numerów ani funkcji omijania systemów antyfraudowych i ograniczeń weryfikacji.

### 4. Skype-Clone-master.zip — dodatkowe repozytorium źródłowe

**Pochodzenie wskazane przez README:** `Ronak99/Skype-Clone`; README odsyła również do aktualizowanego forka `Rohit19060/skype_clone`. Licencja MIT (Copyright 2020 Ronak Punase).

**Zakres:** Flutter, Firebase Authentication, Cloud Firestore, Firebase Storage, Google Sign-In, lokalna pamięć Hive/SQLite oraz Agora RTC. Archiwum zawiera dwa pliki APK i plik `google-services.json` z konfiguracją cudzego projektu Firebase.

**Problemy techniczne:** deklarowany zakres Dart SDK `>=2.1.0 <3.0.0`, Android `compileSdkVersion 28` i `targetSdkVersion 28`, stare biblioteki Firebase/Agora i starszy model pluginów Flutter. Nie jest to współczesna baza do bezpośredniego włączenia do Chat+.

**Wynik:** `REVIEWED_NO_CHANGE`. Repozytorium jest przydatnym źródłem wzorców UX i modelowania rozmów/calli, nie gotowym modułem produkcyjnym. Nie kopiować APK, konfiguracji Firebase, identyfikatorów projektu, kluczy API ani reguł backendu. Wszystkie integracje Chat+ muszą używać własnych identyfikatorów i infrastruktury. Wartości z `google-services.json` są traktowane jako konfiguracja obcego projektu, nie jako sekrety Chat+ ani gotowe dane do ponownego użycia.

**Do wykorzystania koncepcyjnie:** lista konwersacji, ekran czatu, profile uczestników, obsługa załączników, UX rozmowy głosowej/wideo oraz przepływy stanów połączenia. Implementację produktu tworzyć natywnie w istniejącym Android/Jetpack Compose Chat+, nie wprowadzać drugiego równoległego Flutter shell.

### 5. skypeopensource2-master.zip

**Zawartość:** historyczny klient sieci Skype oparty według README na reverse engineeringu oryginalnego klienta Skype 5.5. Zawiera duży zestaw C/C++, Windows Visual Studio 2010 projects oraz binaria EXE/DLL/PDB. Nie znaleziono pliku LICENSE.

**Wynik:** `QUARANTINED`. Nie kopiować ani nie uruchamiać źródeł/binariów, nie odtwarzać starego protokołu, nie implementować nieoficjalnego połączenia do sieci Skype. Brak licencji oraz ryzyko bezpieczeństwa i niezgodności protokołu wykluczają tę integrację.

### 6. skype-docs-main.zip

**Zawartość:** historyczna dokumentacja Skype Web SDK, App SDK, URI i API Skype for Business. README rozdziela licencje: dokumentacja i treści na CC BY 4.0, kod na MIT.

**Wynik:** `PRESERVED`. Można używać do historycznego porównania pojęć, wzorców spotkań, połączeń i dokumentowania zachowań. Każde przejęcie fragmentu treści musi zachować atrybucję CC BY 4.0; fragmenty kodu wymagają zachowania MIT. Przed implementacją należy sprawdzić, czy wskazany interfejs nadal istnieje i jest wspierany.

### 7. OfficeDocs-SkypeForBusiness-live.zip

**Zawartość:** dokumentacja Microsoft Skype for Business: administracja, telekomunikacja, wdrożenia i zarządzanie. README podaje CC BY 4.0 dla dokumentacji i MIT dla kodu.

**Wynik:** `PRESERVED`. Materiał do analizy architektur komunikacji biznesowej, polityk, numeracji i administracji. Nie oznacza dostępności ani wsparcia dawnych usług cloud API. Zachować rozdzielenie praw do dokumentacji i kodu oraz atrybucję.

### 8. Skype4Py-master.zip

**Zawartość:** biblioteka Python do sterowania uruchomionym klientem desktopowym Skype przez lokalne API/IPC. README deklaruje Python 2.x i opisuje zależności od historycznego klienta desktopowego. Licencja BSD-style.

**Wynik:** `REVIEWED_NO_CHANGE`. Nie nadaje się do Androida, nie jest nowym transportem komunikacyjnym i nie zastępuje API usługowego. Pozostaje materiałem historycznym; nie dodawać do zależności Chat+.

## Weryfikacja statusu usług Skype

Microsoft potwierdza, że Skype Consumer został wycofany 5 maja 2025 r.; aktualizacja strony pomocy wskazuje również zakończenie wszystkich subskrypcji Skype Number w maju 2026 r. Skype for Business Online został wycofany 31 lipca 2021 r. Nie oznacza to automatycznie końca każdej instalacji Skype for Business Server on-premises.

Źródła pierwotne:
- Microsoft Support, Skype retirement: https://support.microsoft.com/en-us/skype/skype-is-retiring-in-may-2025-what-you-need-to-know
- Microsoft Lifecycle, Skype for Consumer: https://learn.microsoft.com/en-us/lifecycle/products/skype-for-consumer
- Microsoft Learn, Skype for Business Online retirement: https://learn.microsoft.com/en-us/MicrosoftTeams/skype-for-business-online-retirement

W Chat+ nie projektujemy integracji z siecią Skype Consumer ani nie używamy nazwy Skype jako obietnicy interoperacyjności. Budujemy własną, niezależną komunikację Chat+.

## Docelowa architektura komunikacji Chat+

### Moduły domenowe

- `Conversation`: rozmowa 1:1, grupowa, wątek, uczestnicy i uprawnienia.
- `Message`: treść, typ, załączniki, reply/thread, edycja, usunięcie, wersja i status synchronizacji.
- `MessageReceipt`: sent, delivered, read oraz osobny stan błędu.
- `Presence`: online, away, busy, offline; status wygaszany po utracie heartbeat.
- `CallSession`: głos/wideo, uczestnicy, role, signaling state i media state.
- `CallDevice`: aktywne urządzenia, routing audio, kamera, mikrofon i uprawnienia.
- `PhoneIdentity`: numer w formacie E.164 i zweryfikowane własności/zgody; nie utożsamia numeru telefonu z tożsamością konta.
- `MessagingProvider`, `CallSignalingProvider`, `CallMediaProvider`, `PhoneNumberMetadataProvider`, `SmsProvider`: interfejsy domenowe, a nie bezpośrednie zależności UI od SDK.

### Warstwa transportowa

- Czat: HTTPS do operacji trwałych plus realtime transport/signaling; lokalny outbox i synchronizacja.
- Głos/wideo: osobny kontrakt mediów; WebRTC lub dostawca RTC wybrany dopiero po porównawczym POC, audycie licencji/ABI i testach na Androidzie.
- Push: notyfikacje o zdarzeniach, bez umieszczania w nich treści prywatnej lub sekretów.
- Załączniki: obiektowy storage z krótkotrwałymi URL, checksum, quota, skanowaniem MIME i kontrolą dostępu.
- SMS: oddzielny adapter dostawcy, nie kanał publicznego odbioru OTP.

### Offline-first i niezawodność

- Każda operacja wychodząca otrzymuje idempotency key.
- Lokalna kolejka outbox zapisuje wiadomość przed wysyłką.
- Konflikty edycji mają wersje/ETag i rozstrzyganie deterministyczne.
- Kolejność wiadomości wynika z serwerowego sequence ID, nie wyłącznie zegara telefonu.
- Duplikaty callbacków SMS/call są nieszkodliwe.
- Retry ma backoff, jitter, timeout i limit kosztów.
- UI ma Idle/Loading/Success/Empty/Error/Offline/Cancelled.

### Stany połączenia

`Idle → Ringing → Connecting → Active → Reconnecting → Ending → Ended`; odrębne przejścia `Failed` i `Cancelled`. Każde przejście jest kontrolowane przez reducer, a po restarcie UI odtwarzany jest bezpieczny snapshot sesji. Foreground service, audio focus, Bluetooth routing, runtime permissions i Android Telecom integration są osobnymi elementami do testów.

### Prywatność i Blue Team

- E2EE nie może być deklarowane, dopóki model kluczy, multi-device, backup, rotacja, odzyskiwanie i testy kryptograficzne nie przejdą audytu.
- Domyślne logi nie zawierają treści wiadomości, numerów w pełnej postaci, SMS OTP, tokenów, kluczy ani URL z podpisanymi parametrami.
- Kontakty i książka telefoniczna są odczytywane tylko po jawnej zgodzie; synchronizacja kontaktów jest opcjonalna.
- Publiczne współdzielone skrzynki SMS i masowe numery jednorazowe nie są funkcją Chat+.
- Użytkownik może zgłosić, zablokować i wyciszyć rozmowę; wymagane są anti-spam, rate limit i mechanizm nadużyć.
- Załączniki są walidowane pod kątem MIME rzeczywistego, rozmiaru, hash i bezpiecznego przechowywania; nie otwierać automatycznie.

## Propozycje i bramki roadmap

1. **COM-01 — modele domenowe i kontrakty:** model rozmowy/wiadomości/receipt/presence/call/phone identity; testy jednostkowe stanów.
2. **COM-02 — offline message pipeline:** Room outbox, idempotency, sequence ID, konflikty, retry i symulacje offline.
3. **COM-03 — natywne Compose UI:** lista rozmów, czat, załączniki, profile uczestników, dostępność, RTL i adaptacja ekranów.
4. **COM-04 — signaling i call state machine:** fake provider, testy reducerów i przejść połączenia.
5. **COM-05 — RTC POC:** porównanie WebRTC z dostawcami RTC; CPU/network/battery/thermal, jakość połączenia, licencje, ABI i fallback.
6. **COM-06 — SMS provider:** tylko własne/zgodnie dzierżawione numery, opt-in, koszty, status callbacks, antyspam i retencja.
7. **COM-07 — phone number UX:** natywny Compose input, E.164, aktualne metadane regionów i testy numerów międzynarodowych.
8. **COM-08 — security/privacy:** permission matrix, abuse handling, secret redaction, data retention, export/delete i testy regresji.

Żaden z tych etapów nie jest oznaczony jako wdrożony przez samą analizę archiwów.

## Decyzja końcowa dla Batch 003

- **Integracja bezpośrednia:** brak bezpiecznego, gotowego do włączenia kodu z tej partii.
- **Integracja koncepcyjna:** Skype Clone jako referencja UX; docs Skype jako materiał historyczny; VirtualPhoneNumber wyłącznie jako źródło ryzyk i pojęć.
- **Adaptery własne Chat+:** messaging, signaling, RTC, E.164, SMS dla własnych i legalnie kontrolowanych numerów.
- **Kwarantanna:** OnlineSimBot, High-Delivery OTP material, skypeopensource2 oraz wszystkie ich niezweryfikowane lub credential-like artefakty.
- **Duplikaty:** ion-intl-tel-input i dCache są już w Batch 002; nie kopiować ponownie.

To jest inwentaryzacja i decyzja architektoniczna. Nie potwierdza builda, działania zdalnych providerów ani testów Android E2E.
