# Model download/import — punkty 2.1.6–2.2.5

Wdrożono własny host-side reference implementation w `chatcore/model_download.py`
oraz Android adapter SAF w `GgufSafImporter.kt`.

Zakres obejmuje:

- ETag/If-Range, Range/206 i bezpieczny restart, gdy serwer ignoruje Range;
- retry ograniczony liczbą prób, kontrolę rozmiaru i SHA-256 przed atomowym promote;
- quota, usuwanie modeli, czyszczenie starych `.gguf.part` i odzyskiwanie po restarcie;
- manifest repo/revision/path/quantization/size/SHA/LFS/licence/date;
- blokadę gated/private HF bez jawnej akceptacji warunków i tokenu dla repo prywatnego;
- import SAF do app-private storage, ochronę path traversal, limit miejsca,
  walidację magic `GGUF`, SHA-256, TOCTOU przez hash strumienia i atomową finalizację.

Weryfikacja lokalna: 7 testów model download/import `OK`, pełna regresja uruchomiona.
Android Gradle/instrumentation pozostaje HIL, ponieważ runner tego środowiska nie
udostępnia `kotlinc`/Android SDK; nie jest oznaczony jako fizyczny PASS.
