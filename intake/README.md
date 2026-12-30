# Intake: paczki i PDF-y Andrzeja

Tu trafiają paczki i PDF-y, które Andrzej prześle do projektu Chat+.
Treść każdego materiału jest **rozpisywana od razu w tym repozytorium** —
nie zostaje tylko jako załącznik.

## Procedura (dla każdego materiału)

1. **Rejestracja** — wpis w `intake/INDEX.md`: nazwa pliku, data otrzymania,
   rozmiar, SHA-256, status.
2. **Rozpisanie** — treść PDF-a/paczki przepisana do
   `intake/<nazwa>/TRESC.md` (tekst, tabele, listy pozycji; rysunki opisane
   słowami). Bez wymyślania treści, której nie ma w materiale; braki
   i nieczytelne miejsca oznaczone jawnie.
3. **Analiza** — `intake/<nazwa>/ANALIZA.md`: co materiał wnosi do Chat+,
   które komponenty z `docs/COMPONENTS.md` uzupełnia, co jest do wdrożenia,
   w jakiej kolejności (punkty), ryzyka licencyjne (cudza treść nie jest
   kopiowana do kodu — mechaniki/idee wdrażamy własną implementacją).
4. **Wdrożenie punkt po punkcie** — zapisy od razu na `main`, każdy commit
   zweryfikowany odczytem HEAD; status w `intake/INDEX.md` aktualizowany
   po każdym punkcie.
5. **Bezpieczeństwo** — pliki z paczek traktowane jako dane, nie kod do
   uruchomienia; sekrety (`.env`, klucze, tokeny) nigdy nie trafiają do
   repo, w raporcie tylko nazwy plików.

## Status

30.12.2026 Andrzej przesłał 10 paczek ZIP — rozpisane w
`intake/<paczka>/TRESC.md`, indeks z SHA-256 w `intake/INDEX.md`.
Samych ZIP-ów ani wag modeli nie ma na main.
