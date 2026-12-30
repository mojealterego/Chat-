# Chat+ — dostępność i języki

Stan na 2026-12-30, gałąź `main`. Kod własny, 0 zł, bez LICENSE
(decyzja Andrzeja 2026-12-30).

## Katalog tekstów PL/EN (`chatcore/i18n.py`)

- Jeden katalog dla modułów: etykiety nawigacji 13 modułów
  (12 dotychczasowych + Ustawienia), akcje wspólne, ekran
  Ustawienia, opisy dostępności `a11y.*` dla TalkBack.
- PL jest językiem źródłowym i fallbackiem; brak klucza w EN
  zwraca PL, brak w PL to błąd programisty (`KeyError`).
- `validate_catalog()` pilnuje: te same klucze PL/EN, brak
  pustych tekstów, zgodne placeholdery `{nazwa}`.
- W Androidzie etykiety modułów i nagłówek przełączają się
  PL/EN od razu po zmianie w Ustawieniach; pełne podpięcie
  wszystkich kart pod katalog to kolejny krok (karty modułów
  nadal mają teksty PL w kodzie — uczciwie, nie udajemy
  kompletnego tłumaczenia).

## Ustawienia (`chatcore/settings.py` + ekran Ustawienia)

- Język interfejsu: Polski / English.
- Rozmiar tekstu: skala 0,85–1,50 co 0,05, dokładana do
  systemowej skali czcionki Androida (typografia Material 3
  skalowana w `scaledTypography`).
- Tryb ciemny: systemowy / jasny / ciemny
  (`lightColorScheme` / `darkColorScheme`).
- Model walidowany fail-closed, serializacja zgodna z kategorią
  „ustawienia" eksportu danych (`chatcore/privacy.py`).
  W szkielecie stan jest lokalny (remember); trwały zapis
  DataStore dochodzi z warstwą danych na urządzeniu.

## Audyt dostępności ekranów (`chatcore/accessibility.py`)

1. **Cele dotykowe ≥ 48 dp** — wszystkie przyciski ekranów idą
   przez wrappery `A11yButton` / `A11yOutlinedButton`
   z `heightIn(min = 48.dp)`; audyt źródła pilnuje, że surowe
   `Button(` / `OutlinedButton(` występują tylko wewnątrz
   wrapperów.
2. **TalkBack** — przyciski modułów i wyborów mają
   `contentDescription` ze stanem („Modul Czat, wybrany",
   „Archetyp: narrative, wybrana opcja"), przyciski +/− mają
   opisy słowne zamiast samego znaku, pole czatu ma opis,
   nagłówki mają `semantics { heading() }`, ikony bez opisu
   są zakazane audytem.
3. **Kontrast tokenów WCAG AA** — pary pierwszoplanowy/tło
   motywu jasnego i ciemnego liczone wzorem WCAG 2.x,
   wszystkie ≥ 4,5:1 (zmierzone: jasny 6,39–17,09:1,
   ciemny 5,52–14,41:1).

Audyt działa w testach (`test_i18n_accessibility.py`) na
prawdziwym `MainActivity.kt` z repo — regresja w ekranach
wywraca test, nie przechodzi po cichu.

## Czeka na urządzenie

Przebudowa APK (pamięć środowiska), test TalkBack na telefonie,
sprawdzenie skali tekstu 150% i trybu ciemnego na żywo.
