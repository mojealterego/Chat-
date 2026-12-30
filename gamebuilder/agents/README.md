# Agenci Game Buildera — punkt 3 planu MVP

Lokalny LLM GGUF i role agentów. Kod własny, koszt 0 zł, bez
pobierania wag i bez kopiowania cudzego kodu.

## Co działa

- `roles.py` — 4 role z kontraktami wejścia/wyjścia JSON IR:
  reżyser/GDD, mechanika, narracja, QA/walidator. Aktywny potok
  to dokładnie te 4 role, w tej kolejności.
- `grammar.py` — ograniczenia wyjścia: gramatyka GBNF (składnia
  JSON) dla llama.cpp + twarda ekstrakcja po stronie hosta; wyjście
  inne niż jeden dokument JSON IR jest odrzucane.
- `loop.py` — pętla prompt → model → walidator z punktu 1 →
  poprawka. Dokument przechodzi dalej tylko po walidatorze;
  po 3 próbach pętla zwraca porażkę z historią (fail-closed).
- `engine.py` — interfejs `LlmEngine`, deterministyczny
  `MockLlmEngine` (offline, do testów i trybu bez modelu) oraz
  kontraktowy adapter `LlamaCppEngine` (zewnętrzna binarka
  llama-cli, MIT; gramatyka GBNF; mmap).
- `model.py` — kontrakt modelu: plik GGUF wskazany przez
  użytkownika, weryfikacja nagłówka i SHA-256 przed użyciem,
  licencja wag w rejestrze. Wagi nie są w repo i nic się samo
  nie pobiera.

## Uruchomienie (mock, offline)

```bash
python3 -m gamebuilder.agents "Platformowka o latarni morskiej"
python3 -m unittest discover -s gamebuilder/tests -v
```

## Czego jeszcze nie ma (uczciwie)

- Prawdziwej inferencji na telefonie: adapter llama.cpp jest
  kontraktowy (CLI na desktopie/serwerze). Wbudowanie llama.cpp
  przez JNI/NDK (KleidiAI CPU, wyrównanie 16 KB) i wybór wag
  GGUF z licencją to osobny krok po decyzji o modelu; rejestr
  komponentów ma llama.cpp jako włączony prio 5 (MIT).
- Ekran Android pokazuje role i status silnika; czat z agentami
  na urządzeniu dochodzi razem z inferencją JNI.

Następny punkt planu: 4 — GDD i schematy (Kreator Gier, JSON IR
jako format edytora) albo dokończenie inferencji JNI, wg decyzji.
