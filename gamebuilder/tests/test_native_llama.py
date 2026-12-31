#!/usr/bin/env python3
"""Testy kontraktów warstwy natywnej llama.cpp JNI (włączanie rdzenia).

Bez NDK/urządzenia weryfikujemy spójność: symbole JNI = external fun
Kotlin, commit przypięty f7b4d5d wszędzie ten sam, fail-closed,
16 KB, brak skopiowanego kodu llama.cpp w repo.
"""
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[2]
ANDROID = ROOT / "gamebuilder" / "android"
KT = ANDROID / "app/src/main/java/pl/mojealterego/chatplus/gamebuilder"
COMMIT = "f7b4d5d"


def read(path):
    return path.read_text(encoding="utf-8")


class TestNativeLlama(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cmake = read(ANDROID / "app/src/main/cpp/CMakeLists.txt")
        cls.jni = read(ANDROID / "app/src/main/cpp/chatplus_llama_jni.cpp")
        cls.engine = read(KT / "ModelEngine.kt")
        cls.main = read(KT / "MainActivity.kt")
        cls.chat = read(KT / "AppChatCards.kt")
        cls.gradle = read(ANDROID / "app/build.gradle.kts")
        cls.doc = read(ANDROID / "NATIVE-LLAMA.md")

    def test_jni_symbols_match_kotlin_externals(self):
        externals = re.findall(r"external fun (\w+)", self.engine)
        self.assertEqual(
            sorted(externals),
            ["nativeFree", "nativeGenerate", "nativeLoad", "nativeStatus"])
        for name in externals:
            symbol = ("Java_pl_mojealterego_chatplus_gamebuilder_"
                      f"LlamaCppModelEngine_{name}")
            self.assertIn(symbol, self.jni)

    def test_pinned_commit_everywhere(self):
        for text in (self.cmake, self.jni, self.engine, self.doc):
            self.assertIn(COMMIT, text)
        self.assertIn(f'LLAMA_CPP_COMMIT = "{COMMIT}"', self.engine)

    def test_no_llama_code_copied_stub_fail_closed(self):
        # Zależność zewnętrzna przez LLAMA_CPP_DIR, stub bez inferencji.
        self.assertIn("LLAMA_CPP_DIR", self.cmake)
        self.assertIn("CHATPLUS_LLAMA_AVAILABLE", self.jni)
        self.assertIn("return -100", self.jni)  # stub nativeLoad
        self.assertNotIn('#include "ggml', self.jni.replace(
            '#include "llama.h"', ""))

    def test_kotlin_fail_closed_sha256(self):
        self.assertIn("SHA-256", self.engine)
        self.assertIn("fail-closed", self.engine)
        self.assertIn("class MockModelEngine", self.engine)
        self.assertIn("interface ModelEngine", self.engine)
        self.assertIn("fun modelStatus()", self.engine)

    def test_16kb_and_abi(self):
        self.assertIn("max-page-size=16384", self.cmake)
        self.assertIn("arm64-v8a", self.gradle)
        self.assertIn("useLegacyPackaging = false", self.gradle)

    def test_native_build_opt_in_and_chat_screen(self):
        self.assertIn("chatplus.native", self.gradle)
        self.assertIn("externalNativeBuild", self.gradle)
        self.assertIn("ChatCard(language", self.main)
        self.assertIn("MockModelEngine()", self.chat)
        self.assertIn("LlamaCppModelEngine(null, null)", self.chat)


if __name__ == "__main__":
    unittest.main()
