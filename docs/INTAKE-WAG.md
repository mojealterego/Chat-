# Intake wag GGUF — procedura (Granite 4.0 jako pierwszy)

Stan na 2026-12-30. Przygotowanie, nie pobranie: w repo nie ma wag,
hashów ani URL-i plików GGUF. Nic tu nie jest wymyślone — pola
nieznane są oznaczone „do weryfikacji przy pobraniu" i dopiero
wtedy trafiają do katalogu (`chatcore/catalog.py`, pola `intake`).
Bez LICENSE własnego kodu Chat+ (decyzja Andrzeja 2026-12-30).

## Dlaczego Granite 4.0 pierwszy

Z intake paczki `granite-4.0` (`intake/granite-4.0/TRESC.md`,
paczka `granite-4.0-language-models-main.zip`, SHA-256 paczki
`ad2dfcc8e6f9b960d80d56c0da4203138c83f1b7e0418d296a2c6c1d3f765bb6`):

- licencja **Apache-2.0 dla kodu i wag** (plik `LICENSE` w paczce,
  README deklaruje wprost publiczne wydanie wszystkich modeli
  Granite 4.0 na Apache 2.0, użycie badawcze i komercyjne wolne) —
  najczystsza sytuacja licencyjna spośród paczek modelowych,
  bez osobnych warunków wag (inaczej niż Gemma Terms of Use,
  warunki bazowe destylatów DeepSeek-R1 i niezweryfikowany
  Falcon-H1);
- warianty micro/tiny projektowane do środowisk o ograniczonych
  zasobach, wielojęzyczne, tool calling i ustrukturyzowany JSON —
  pasują do czatu i agentów Chat+ na telefonie;
- decyzja z intake: **włączyć**, priorytet 4/5, z atrybucją/NOTICE.

## Kandydaci

| Model | Parametry | Kwantyzacja | Rozmiar pliku | RAM (szacunek) |
|---|---|---|---|---|
| Granite 4.0 Micro (`granite-4.0-micro`) | 3B | Q4_K_M | ok. 1,9 GB — szacunek, do weryfikacji przy pobraniu | ok. 3 GB |
| Granite 4.0 Tiny (`granite-4.0-tiny`) | 7B | Q4_K_M | ok. 4,4 GB — szacunek, do weryfikacji przy pobraniu | ok. 6 GB |

Szacunki wynikają z liczby parametrów i kwantyzacji Q4_K_M;
nie są danymi producenta. Dokładny rozmiar, nazwa pliku i SHA-256
pochodzą wyłącznie z oficjalnego źródła przy pobraniu. Micro jest
pierwszym kandydatem na telefon; Tiny tylko na urządzenia z
wystarczającą pamięcią RAM (budżet modułu „modele" w
`chatcore/performance.py` to 1024 MB pamięci roboczej aplikacji —
wagi mmapowane przez llama.cpp nie wliczają się w całości, ale
strażnik termiczny ADPF degraduje/pauzuje inferencję przy
przegrzaniu).

## Oficjalne źródło

- Organizacja **ibm-granite na Hugging Face** (kolekcja wskazana
  w intake paczki; wagi nie były w paczce ZIP).
- Konkretne repozytorium GGUF i nazwa pliku: **do weryfikacji przy
  pobraniu** — wybieramy repo prowadzone przez IBM (nie mirror
  osoby trzeciej), sprawdzamy kartę modelu i plik licencji w tym
  repo. URL-a nie zapisujemy w katalogu, dopóki nie zostanie
  zweryfikowany; katalog trzyma `source_org`, a `source_repo` i
  `file_name` uzupełnia intake.
- Pobranie na urządzeniu użytkownika, 0 zł, bez kont płatnych;
  token Hugging Face tylko jeśli źródło go wymaga — wtedy w
  Android Keystore (kontrakt `TokenStore`), nigdy w repo/logach.

## Procedura intake krok po kroku

1. **Weryfikacja źródła**: repo organizacji ibm-granite, karta
   modelu Granite 4.0 Micro/Tiny instruct, licencja Apache-2.0
   potwierdzona w karcie/pliku LICENSE tego repo (nie tylko
   w paczce dokumentacji). Wynik: `intake.license_verified`
   zostaje `true` albo intake staje.
2. **Wybór pliku**: GGUF Q4_K_M wariantu instruct. Zapisujemy
   dokładną nazwę pliku (`intake.file_name`) i rozmiar w bajtach
   ze strony źródła (`intake.size_bytes`).
3. **SHA-256**: hash publikowany przez źródło (Hugging Face
   pokazuje SHA-256 pliku LFS) wpisujemy do katalogu (`sha256`)
   przed pobraniem. Jeśli źródło hasha nie publikuje, liczymy go
   po pierwszym pobraniu i oznaczamy jako policzony lokalnie —
   model nie przechodzi do statusu `zweryfikowany` na samym
   zaufaniu do pobrania.
4. **Status `gotowy-do-pobrania`**: dopiero gdy `source_repo`,
   `file_name`, `size_bytes`, `sha256` i zweryfikowana licencja
   są w katalogu — pilnuje tego `validate_catalog()`.
5. **Pobranie na urządzeniu**: menedżer modeli (`chatcore/manager.py`)
   pobiera wznawialnie do pliku `.part` (Range), po zakończeniu
   weryfikuje SHA-256 fail-closed: niezgodność = plik odrzucony,
   model nie jest `ready`. Bez hasha w katalogu `finalize`
   odmawia.
6. **Statusy**: `przygotowany` → `gotowy-do-pobrania` → `pobrany`
   → `zweryfikowany` (hash zgodny na urządzeniu). Dopiero
   `zweryfikowany` pozwala oznaczyć model `verified` w katalogu.
7. **NOTICE**: wpis atrybucji IBM Granite (Apache-2.0) dopisywany
   przy włączeniu wag; tekst licencji dołączany do dystrybucji
   zgodnie z Apache-2.0.
8. **Test na urządzeniu**: ładowanie przez llama.cpp JNI
   (przypięty commit `f7b4d5d`, mmap, 16 KB), pierwszy czat,
   tool calling/JSON, termika ADPF, zużycie RAM względem
   szacunku z tabeli — wyniki do `docs/STATUS.md`.

## Czego nie robimy

- Nie pobieramy wag do repozytorium ani do środowiska budowania;
  wagi żyją tylko na urządzeniu użytkownika.
- Nie wpisujemy hashów, URL-i ani rozmiarów „z pamięci" — każde
  pole intake ma źródło albo wartość `None` (do weryfikacji).
- Modele warunkowe (DeepSeek-R1 destylaty, Gemma, Falcon-H1)
  nie przechodzą intake przed zdjęciem warunku licencyjnego;
  pilnuje tego walidator katalogu.
- APK czeka na pamięć środowiska — intake wag nie wymaga buildu
  i go nie forsuje.
