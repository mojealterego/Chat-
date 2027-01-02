#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "[0/11] Provenance registry consistency and completeness gate"
python3 tools/provenance_registry.py build --check --require-complete

echo "[0.6/11] SBOM and NOTICE consistency"
python3 tools/sbom_notice.py --check

echo "[0.7/11] Supply-chain manifest and wrapper checksum"
python3 tools/supply_chain_gate.py
python3 tools/omega_repro_build.py --check
python3 tools/omega_gradle.py
echo "[0.7c/11] Omega Java/Gradle/Android SDK toolchain lock"
python3 tools/omega_toolchain.py validate
python3 tools/omega_toolchain.py plan
python3 tools/omega_network.py health
echo "[0.8/11] Omega storage, retention and Git LFS policy"
python3 tools/omega_storage_policy.py validate
echo "[1.1-1.10/11] Omega platform architecture, contracts, reliability and test pyramid"
python3 tools/omega_platform_gate.py
echo "[2.1.6-2.2.5/11] Omega model downloader, quota, manifests and SAF/GGUF policy"
python3 -m unittest tests.test_model_download
echo "[2.3.1-2.3.10/11] Omega inference runtime and CPU benchmark"
python3 -m unittest tests.test_inference_runtime
python3 tools/omega_inference_benchmark.py

echo "[1/11] Python regression tests"
python3 -m unittest discover -s tests -v

echo "[2/11] Android string contract"
python3 tools/validate_android_strings.py android/app/src/main/res

echo "[3/11] XML/SVG well-formedness"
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

    echo "[4/11] Kotlin chat domain smoke test"
    kotlinc \
      android/app/src/main/java/io/github/mojealterego/chatplus/domain/chat/ChatUiState.kt \
      tools/kotlin/ChatUiStateSmoke.kt \
      -include-runtime -d "$TMP_DIR/chatplus-domain-smoke.jar"
    java -jar "$TMP_DIR/chatplus-domain-smoke.jar"

    echo "[5/11] Kotlin GGUF domain smoke test"
    kotlinc \
      android/app/src/main/java/io/github/mojealterego/chatplus/domain/model/GgufModel.kt \
      android/app/src/main/java/io/github/mojealterego/chatplus/domain/model/ModelRuntimeSettings.kt \
      tools/kotlin/GgufModelSmoke.kt \
      -include-runtime -d "$TMP_DIR/chatplus-gguf-domain-smoke.jar"
    java -jar "$TMP_DIR/chatplus-gguf-domain-smoke.jar"

    echo "[6/11] Kotlin GGUF download policy smoke test"
    kotlinc \
      android/app/src/main/java/io/github/mojealterego/chatplus/domain/model/ModelDownloadPolicy.kt \
      tools/kotlin/ModelDownloadPolicySmoke.kt \
      -include-runtime -d "$TMP_DIR/chatplus-gguf-download-policy-smoke.jar"
    java -jar "$TMP_DIR/chatplus-gguf-download-policy-smoke.jar"

    echo "[7/11] Kotlin verified model-file replacement smoke test"
    kotlinc \
      android/app/src/main/java/io/github/mojealterego/chatplus/data/model/ModelFileFinalizer.kt \
      tools/kotlin/ModelFileFinalizerSmoke.kt \
      -include-runtime -d "$TMP_DIR/chatplus-model-file-finalizer-smoke.jar"
    java -jar "$TMP_DIR/chatplus-model-file-finalizer-smoke.jar"

    echo "[8/11] Kotlin safe model partial-file smoke test"
    kotlinc \
      android/app/src/main/java/io/github/mojealterego/chatplus/data/model/ModelPartialFile.kt \
      tools/kotlin/ModelPartialFileSmoke.kt \
      -include-runtime -d "$TMP_DIR/chatplus-model-partial-file-smoke.jar"
    java -jar "$TMP_DIR/chatplus-model-partial-file-smoke.jar"

    echo "[9/11] Kotlin GGUF download request policy smoke test"
    kotlinc \
      android/app/src/main/java/io/github/mojealterego/chatplus/domain/model/GgufModel.kt \
      android/app/src/main/java/io/github/mojealterego/chatplus/domain/model/ModelDownloadRequestPolicy.kt \
      tools/kotlin/ModelDownloadRequestPolicySmoke.kt \
      -include-runtime -d "$TMP_DIR/chatplus-download-request-policy-smoke.jar"
    java -jar "$TMP_DIR/chatplus-download-request-policy-smoke.jar"

    echo "[10/11] Kotlin model storage safety smoke test"
    kotlinc \
      android/app/src/main/java/io/github/mojealterego/chatplus/data/model/ModelStorageSafety.kt \
      tools/kotlin/ModelStorageSafetySmoke.kt \
      -include-runtime -d "$TMP_DIR/chatplus-model-storage-safety-smoke.jar"
    java -jar "$TMP_DIR/chatplus-model-storage-safety-smoke.jar"

    echo "[11/11] Kotlin no-follow model file integrity smoke test"
    kotlinc \
      android/app/src/main/java/io/github/mojealterego/chatplus/data/model/ModelFileIntegrity.kt \
      tools/kotlin/ModelFileIntegritySmoke.kt \
      -include-runtime -d "$TMP_DIR/chatplus-model-file-integrity-smoke.jar"
    java -jar "$TMP_DIR/chatplus-model-file-integrity-smoke.jar"
else
    echo "SKIP: kotlinc/java unavailable"
fi

if command -v gradle >/dev/null 2>&1 && { [[ -n "${ANDROID_HOME:-}" ]] || [[ -n "${ANDROID_SDK_ROOT:-}" ]]; }; then
    echo "Android SDK and Gradle detected; running Android unit tests and debug assembly"
    gradle :android:app:testDebugUnitTest :android:app:assembleDebug
else
    echo "SKIP: Android Gradle build requires Gradle 9.6+ and Android SDK API 37"
fi
