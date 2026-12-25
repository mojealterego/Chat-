#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "[1/8] Python regression tests"
python3 -m unittest discover -s tests -v

echo "[2/8] Android string contract"
python3 tools/validate_android_strings.py android/app/src/main/res

echo "[3/8] XML/SVG well-formedness"
python3 - <<'PY'
from pathlib import Path
import xml.etree.ElementTree as ET

roots = [Path("android/app/src/main/res")]
files = sorted(path for root in roots for path in root.rglob("*.xml"))
if not files:
    raise SystemExit("No Android XML resources found")
for path in files:
    ET.parse(path)
ET.parse("branding/chatplus-mark.svg")
print(f"Validated {len(files)} Android XML files and the SVG brand master")
PY
python3 tools/validate_chatplus_brand.py

if command -v kotlinc >/dev/null 2>&1 && command -v java >/dev/null 2>&1; then
    TMP_DIR="$(mktemp -d)"
    trap 'rm -rf "$TMP_DIR"' EXIT

    echo "[4/8] Kotlin chat domain smoke test"
    kotlinc \
      android/app/src/main/java/io/github/mojealterego/chatplus/domain/chat/ChatUiState.kt \
      tools/kotlin/ChatUiStateSmoke.kt \
      -include-runtime -d "$TMP_DIR/chatplus-domain-smoke.jar"
    java -jar "$TMP_DIR/chatplus-domain-smoke.jar"

    echo "[5/8] Kotlin GGUF domain smoke test"
    kotlinc \
      android/app/src/main/java/io/github/mojealterego/chatplus/domain/model/GgufModel.kt \
      android/app/src/main/java/io/github/mojealterego/chatplus/domain/model/ModelRuntimeSettings.kt \
      tools/kotlin/GgufModelSmoke.kt \
      -include-runtime -d "$TMP_DIR/chatplus-gguf-domain-smoke.jar"
    java -jar "$TMP_DIR/chatplus-gguf-domain-smoke.jar"

    echo "[6/8] Kotlin GGUF download policy smoke test"
    kotlinc \
      android/app/src/main/java/io/github/mojealterego/chatplus/domain/model/ModelDownloadPolicy.kt \
      tools/kotlin/ModelDownloadPolicySmoke.kt \
      -include-runtime -d "$TMP_DIR/chatplus-gguf-download-policy-smoke.jar"
    java -jar "$TMP_DIR/chatplus-gguf-download-policy-smoke.jar"

    echo "[7/8] Kotlin verified model-file replacement smoke test"
    kotlinc \
      android/app/src/main/java/io/github/mojealterego/chatplus/data/model/ModelFileFinalizer.kt \
      tools/kotlin/ModelFileFinalizerSmoke.kt \
      -include-runtime -d "$TMP_DIR/chatplus-model-file-finalizer-smoke.jar"
    java -jar "$TMP_DIR/chatplus-model-file-finalizer-smoke.jar"

    echo "[8/8] Kotlin safe model partial-file smoke test"
    kotlinc \
      android/app/src/main/java/io/github/mojealterego/chatplus/data/model/ModelPartialFile.kt \
      tools/kotlin/ModelPartialFileSmoke.kt \
      -include-runtime -d "$TMP_DIR/chatplus-model-partial-file-smoke.jar"
    java -jar "$TMP_DIR/chatplus-model-partial-file-smoke.jar"
else
    echo "SKIP: kotlinc/java unavailable"
fi

if command -v gradle >/dev/null 2>&1 && { [[ -n "${ANDROID_HOME:-}" ]] || [[ -n "${ANDROID_SDK_ROOT:-}" ]]; }; then
    echo "Android SDK and Gradle detected; running Android unit tests and debug assembly"
    gradle :android:app:testDebugUnitTest :android:app:assembleDebug
else
    echo "SKIP: Android Gradle build requires Gradle 9.6+ and Android SDK API 37"
fi
