# Intake: Architektura Nowego Silnika AI 2027 (2)

- Plik: `Architektura Nowego Silnika AI 2027 _2_.pdf`
- Data intake: 2026-12-30
- Rozmiar: 493620 B, 65 stron A4
- SHA-256: `b08084f1e4b2a6fefdb66c5e11923d3a901929981e6e60babf2603c79a7e7f82`
- Decyzja: **duplikat wariantowy / priorytet 1** — nie wdrażać osobno
- PDF nie trafia na main; ten plik jest jego rozpiską.

## Treść / struktura

Ten sam dokument co wariant (1): Aetheris Engine (Rust/wgpu/MCP),
analiza silników 2027, 4 crate'y (`aetheris-core`, `aetheris-render`,
`aetheris-agent`, `aetheris-editor`), pełny kod źródłowy, kompilacja
`cargo build --release`, cytowane prace.

## Różnice względem wariantu (1)

Porównanie wyekstrahowanego tekstu: 1846 wspólnych unikalnych linii,
198 linii tylko w (1), 87 tylko w (2) — różnice redakcyjne
i drobne różnice kodu, m.in.:

- limit punktów splatów 400 w (2) wobec 800 w (1);
- zaokrąglanie kolorów bez `+ 0.5` w (2);
- inne stałe aproksymacji SCGI (0.14 i dzielenie przez 3.0
  wobec 0.16 i mnożenia przez 0.333 w (1));
- sortowanie `sort_by` zamiast `sort_unstable_by`;
- przeformułowane akapity wstępu i opisy warstw.

Żadna różnica nie zmienia architektury ani decyzji.

## Decyzja

- Wariant (1) jest kanoniczny (pełniejszy, 68 stron).
- Wariant (2) zostaje wyłącznie jako zarejestrowany duplikat
  z hashem; nie implementujemy go osobno i nie kopiujemy kodu.
- Analiza krytyczna i decyzje: `intake/architektura-silnika-ai-2027-1/TRESC.md`.
