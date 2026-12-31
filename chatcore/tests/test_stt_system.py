"""Prawdziwe STT systemowe: logika chatcore + audyt Androida.

Usluga urzadzenia to android.speech.SpeechRecognizer
(SystemStt.kt); chatcore/stt_system.py jest jej wykonywalnym
modelem stanow, testowalnym bez urzadzenia. Kompilacja
i zachowanie na telefonie czekaja na przebudowe APK i test na
urzadzeniu - tu nie udajemy, ze przeszly.
"""
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from chatcore.i18n import STRINGS, validate_catalog
from chatcore.stt_system import (
    ERROR_INSUFFICIENT_PERMISSIONS, ERROR_LANGUAGE_NOT_SUPPORTED,
    ERROR_LANGUAGE_UNAVAILABLE, ERROR_NETWORK, ERROR_NO_MATCH,
    ERROR_SERVER, ERROR_SPEECH_TIMEOUT, LANGUAGE_TAGS,
    STATE_DESTROYED, STATE_ENGINE_MISSING, STATE_ERROR, STATE_IDLE,
    STATE_LANGUAGE_UNSUPPORTED, STATE_LISTENING, STATE_NETWORK_ERROR,
    STATE_NO_MATCH, STATE_PERMISSION_MISSING, SttError, SystemStt,
    state_for_error)

ROOT = pathlib.Path(__file__).resolve().parents[2]
KT = (ROOT / "gamebuilder/android/app/src/main/java/pl/mojealterego"
      "/chatplus/gamebuilder")
MANIFEST = (ROOT / "gamebuilder/android/app/src/main"
            "/AndroidManifest.xml")


class TestSystemSttLogic(unittest.TestCase):
    def test_start_czesciowy_koncowy(self):
        stt = SystemStt()
        self.assertEqual(stt.start("pl"), STATE_LISTENING)
        stt.on_partial("czesc")
        stt.on_partial("czesc swiecie")
        self.assertEqual(stt.partial_text, "czesc swiecie")
        self.assertEqual(stt.on_final("Czesc swiecie."), STATE_IDLE)
        self.assertEqual(stt.final_text, "Czesc swiecie.")
        self.assertEqual(stt.partial_text, "")

    def test_brak_uslugi_uczciwy_stan(self):
        stt = SystemStt(service_available=False)
        self.assertEqual(stt.start("pl"), STATE_ENGINE_MISSING)
        self.assertFalse(stt.listening)

    def test_brak_uprawnienia_fail_closed(self):
        stt = SystemStt(permission_granted=False)
        self.assertEqual(stt.start("pl"), STATE_PERMISSION_MISSING)
        self.assertFalse(stt.listening)
        # Po nadaniu uprawnienia przez uzytkownika sesja startuje.
        stt.permission_granted = True
        self.assertEqual(stt.start("pl"), STATE_LISTENING)

    def test_bledy_uslugi_mapowane_na_stany(self):
        self.assertEqual(state_for_error(ERROR_NETWORK),
                         STATE_NETWORK_ERROR)
        self.assertEqual(state_for_error(ERROR_NO_MATCH),
                         STATE_NO_MATCH)
        self.assertEqual(state_for_error(ERROR_SPEECH_TIMEOUT),
                         STATE_NO_MATCH)
        self.assertEqual(
            state_for_error(ERROR_INSUFFICIENT_PERMISSIONS),
            STATE_PERMISSION_MISSING)
        self.assertEqual(
            state_for_error(ERROR_LANGUAGE_NOT_SUPPORTED),
            STATE_LANGUAGE_UNSUPPORTED)
        self.assertEqual(
            state_for_error(ERROR_LANGUAGE_UNAVAILABLE),
            STATE_LANGUAGE_UNSUPPORTED)
        self.assertEqual(state_for_error(ERROR_SERVER), STATE_ERROR)
        stt = SystemStt()
        stt.start("en")
        self.assertEqual(stt.on_error(ERROR_NETWORK),
                         STATE_NETWORK_ERROR)
        self.assertFalse(stt.listening)

    def test_pusty_wynik_to_brak_dopasowania(self):
        stt = SystemStt()
        stt.start("pl")
        self.assertEqual(stt.on_final("   "), STATE_NO_MATCH)
        self.assertEqual(stt.final_text, "")

    def test_stop_czeka_na_wynik_anuluj_porzuca(self):
        stt = SystemStt()
        stt.start("pl")
        stt.on_partial("polowa")
        stt.stop()
        self.assertTrue(stt.listening)
        self.assertTrue(stt.stopping)
        self.assertEqual(stt.on_final("Polowa zdania."), STATE_IDLE)
        stt.start("pl")
        stt.on_partial("porzucane")
        self.assertEqual(stt.cancel(), STATE_IDLE)
        self.assertEqual(stt.partial_text, "")
        self.assertEqual(stt.final_text, "Polowa zdania.")

    def test_zmiana_jezyka_anuluje_sesje(self):
        stt = SystemStt()
        stt.start("pl")
        stt.set_language("en")
        self.assertEqual(stt.state, STATE_IDLE)
        self.assertEqual(stt.language, "en")
        self.assertEqual(LANGUAGE_TAGS, {"pl": "pl-PL", "en": "en-US"})
        with self.assertRaises(SttError):
            stt.set_language("de")
        with self.assertRaises(SttError):
            stt.start("de")

    def test_destroy_zamyka_silnik(self):
        stt = SystemStt()
        stt.start("pl")
        stt.destroy()
        self.assertEqual(stt.state, STATE_DESTROYED)
        with self.assertRaises(SttError):
            stt.start("pl")

    def test_wynik_i_blad_poza_sesja_odrzucane(self):
        stt = SystemStt()
        with self.assertRaises(SttError):
            stt.on_final("z powietrza")
        with self.assertRaises(SttError):
            stt.on_error(ERROR_NETWORK)
        # Czesciowy poza sesja jest ignorowany, nie udaje wyniku.
        stt.on_partial("z powietrza")
        self.assertEqual(stt.partial_text, "")

    def test_drugi_start_w_trakcie_sesji_odrzucany(self):
        stt = SystemStt()
        stt.start("pl")
        with self.assertRaises(SttError):
            stt.start("pl")


class TestSttAndroidStatic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = (KT / "SystemStt.kt").read_text(encoding="utf-8")
        cls.card = (KT / "VoiceCard.kt").read_text(encoding="utf-8")
        cls.main = (KT / "MainActivity.kt").read_text(encoding="utf-8")
        cls.manifest = MANIFEST.read_text(encoding="utf-8")

    def test_prawdziwa_usluga_systemowa(self):
        for token in (
                "import android.speech.SpeechRecognizer",
                "SpeechRecognizer.isRecognitionAvailable",
                "SpeechRecognizer.createSpeechRecognizer",
                "RecognitionListener",
                "RecognizerIntent.ACTION_RECOGNIZE_SPEECH",
                "EXTRA_PARTIAL_RESULTS",
                "RESULTS_RECOGNITION",
                "onPartialResults",
                "stopListening()",
                "recognizer?.cancel()",
                "recognizer?.destroy()",
                '"pl-PL"', '"en-US"'):
            self.assertIn(token, self.engine)

    def test_uczciwe_stany_bledu(self):
        for token in ("ENGINE_MISSING", "PERMISSION_MISSING",
                      "NETWORK_ERROR", "NO_MATCH",
                      "LANGUAGE_UNSUPPORTED",
                      "ERROR_INSUFFICIENT_PERMISSIONS",
                      "ERROR_LANGUAGE_NOT_SUPPORTED",
                      "ERROR_LANGUAGE_UNAVAILABLE",
                      "ERROR_NETWORK", "ERROR_NO_MATCH"):
            self.assertIn(token, self.engine)

    def test_uprawnienie_tylko_po_akcji_uzytkownika(self):
        self.assertIn("Manifest.permission.RECORD_AUDIO", self.card)
        self.assertIn("permissionLauncher.launch(", self.card)
        # Zadnego proszenia o uprawnienie przy wejsciu na ekran:
        # launch nie wystepuje w LaunchedEffect/DisposableEffect.
        for effect in re.findall(
                r"(?:LaunchedEffect|DisposableEffect)\([^)]*\) \{[^}]*\}",
                self.card):
            self.assertNotIn("permissionLauncher", effect)
            self.assertNotIn("RECORD_AUDIO", effect)
        # Silnik jedynie sprawdza stan uprawnienia, nie prosi o nie.
        self.assertIn("checkSelfPermission", self.engine)
        self.assertNotIn("requestPermissions", self.engine)
        self.assertNotIn("requestPermissions", self.card)

    def test_brak_nagrywania_i_zapisu_audio(self):
        for src in (self.engine, self.card):
            for forbidden in ("MediaRecorder", "AudioRecord",
                              "FileOutputStream", "writeBytes"):
                self.assertNotIn(forbidden, src)
        # Bufor audio z uslugi celowo ignorowany.
        self.assertIn("onBufferReceived", self.engine)

    def test_brak_mocka_stt_w_module_glos(self):
        for src in (self.engine, self.card):
            self.assertNotIn("mock", src.lower())
        # Karta grupy STT nie opisuje juz mocka jako rozpoznawania.
        self.assertNotIn("mock", STRINGS["pl"]["karta.glos.grupa_stt"])
        self.assertNotIn("mock", STRINGS["en"]["karta.glos.grupa_stt"])

    def test_manifest_uprawnienie_i_widocznosc_uslugi(self):
        self.assertIn(
            '<uses-permission android:name='
            '"android.permission.RECORD_AUDIO" />', self.manifest)
        self.assertIn("android.speech.RecognitionService",
                      self.manifest)
        # Tylko to jedno uprawnienie w manifeście aplikacji.
        self.assertEqual(self.manifest.count("<uses-permission"), 1)

    def test_karta_wpięta_w_modul_glos_i_talkback(self):
        self.assertIn("VoiceCard(language, chatHistory)", self.main)
        self.assertIn("SystemSttCard(language, history, onAppend)", self.card)
        self.assertIn("engine.start(context, language)", self.card)
        self.assertIn("engine.stop()", self.card)
        self.assertIn("engine.cancel()", self.card)
        self.assertIn("engine.destroy()", self.card)
        self.assertIn("liveRegion = LiveRegionMode.Polite", self.card)
        self.assertIn("heading()", self.card)
        # Przyciski tylko przez wrappery dostepnosci.
        self.assertNotIn("Button(", self.card.replace(
            "A11yButton(", "").replace("A11yOutlinedButton(", ""))

    def test_teksty_stt_w_katalogu_pl_en(self):
        self.assertEqual(validate_catalog(), [])
        keys = [k for k in STRINGS["pl"]
                if k.startswith("karta.glos.stt.")]
        self.assertEqual(len(keys), 17)
        for key in keys:
            self.assertTrue(STRINGS["pl"][key].strip(), key)
            self.assertTrue(STRINGS["en"][key].strip(), key)
            self.assertIn(f'"{key}"', self.card)


if __name__ == "__main__":
    unittest.main()
