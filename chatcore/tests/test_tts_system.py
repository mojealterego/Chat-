"""Prawdziwy TTS systemowy: logika chatcore + audyt Androida.

Silnik urzadzenia to android.speech.tts.TextToSpeech
(SystemTts.kt); chatcore/tts_system.py jest jego wykonywalnym
modelem stanow i kolejki, testowalnym bez urzadzenia. Kompilacja
i zachowanie na telefonie czekaja na przebudowe APK i test na
urzadzeniu - tu nie udajemy, ze przeszly.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from chatcore.i18n import STRINGS, validate_catalog
from chatcore.tts_system import (
    LANG_MISSING_DATA, LANG_NOT_SUPPORTED, LANG_OK, MAX_CHUNK_CHARS,
    STATE_ENGINE_MISSING, STATE_LANGUAGE_MISSING,
    STATE_LANGUAGE_UNSUPPORTED, STATE_READY, STATE_SHUTDOWN,
    SystemTts, TtsError, split_utterance)
from chatcore.voice import ConsentRegistry, VoiceConsentError

ROOT = pathlib.Path(__file__).resolve().parents[2]
KT = (ROOT / "gamebuilder/android/app/src/main/java/pl/mojealterego"
      "/chatplus/gamebuilder")


class TestSplitUtterance(unittest.TestCase):
    def test_pusty_tekst(self):
        self.assertEqual(split_utterance("   "), [])

    def test_krotki_tekst_jeden_fragment(self):
        self.assertEqual(split_utterance("Czesc swiecie."),
                         ["Czesc swiecie."])

    def test_dzielenie_po_zdaniach_w_limicie(self):
        text = " ".join(f"Zdanie numer {i} jest tutaj."
                        for i in range(40))
        chunks = split_utterance(text)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(c) <= MAX_CHUNK_CHARS for c in chunks))
        self.assertEqual(" ".join(chunks), text)

    def test_dlugie_slowo_tniete_twardo(self):
        chunks = split_utterance("x" * 500)
        self.assertTrue(all(len(c) <= MAX_CHUNK_CHARS for c in chunks))
        self.assertEqual("".join(chunks), "x" * 500)


class TestSystemTtsLogic(unittest.TestCase):
    def test_inicjalizacja_gotowa_pl_en(self):
        tts = SystemTts()
        self.assertEqual(tts.initialize("pl"), STATE_READY)
        self.assertEqual(tts.set_language("en"), STATE_READY)
        self.assertEqual(tts.language, "en")

    def test_brak_silnika_uczciwy_stan(self):
        tts = SystemTts(engine_available=False)
        self.assertEqual(tts.initialize("pl"), STATE_ENGINE_MISSING)
        with self.assertRaises(TtsError):
            tts.speak("Czesc")

    def test_brak_danych_jezykowych_i_nieobslugiwany(self):
        tts = SystemTts(language_support={
            "pl": LANG_MISSING_DATA, "en": LANG_OK})
        self.assertEqual(tts.initialize("pl"),
                         STATE_LANGUAGE_MISSING)
        with self.assertRaises(TtsError):
            tts.speak("Czesc")
        # Zmiana jezyka na dostepny odzyskuje gotowosc.
        self.assertEqual(tts.set_language("en"), STATE_READY)
        tts2 = SystemTts(language_support={
            "pl": LANG_NOT_SUPPORTED, "en": LANG_OK})
        self.assertEqual(tts2.initialize("pl"),
                         STATE_LANGUAGE_UNSUPPORTED)

    def test_kolejka_add_flush_stop_shutdown(self):
        tts = SystemTts()
        tts.initialize("pl")
        first = tts.speak("Pierwsza wypowiedź.")
        second = tts.speak("Druga wypowiedź.")
        self.assertEqual(len(tts.pending), 2)
        flushed = tts.speak("Trzecia, pilna.", mode="flush")
        self.assertEqual([u.utterance_id for u in tts.pending],
                         [flushed[0].utterance_id])
        self.assertEqual(first[0].status, "stopped")
        self.assertEqual(second[0].status, "stopped")
        tts.on_utterance_done(flushed[0].utterance_id)
        self.assertEqual(tts.pending, [])
        tts.speak("Czwarta.")
        self.assertEqual(tts.stop(), 1)
        self.assertEqual(tts.pending, [])
        tts.shutdown()
        self.assertEqual(tts.state, STATE_SHUTDOWN)
        with self.assertRaises(TtsError):
            tts.speak("Po shutdown nic nie mowimy.")

    def test_blad_wypowiedzi_raportowany(self):
        tts = SystemTts()
        tts.initialize("en")
        created = tts.speak("Hello there.")
        tts.on_utterance_error(created[0].utterance_id, "synth failed")
        self.assertEqual(created[0].status, "error")
        self.assertEqual(created[0].error, "synth failed")
        with self.assertRaises(TtsError):
            tts.on_utterance_done("chatplus-tts-999")

    def test_klon_tylko_ze_zgoda_fail_closed(self):
        consents = ConsentRegistry()
        tts = SystemTts(consents=consents)
        tts.initialize("pl")
        with self.assertRaises(VoiceConsentError):
            tts.speak("Klon bez zgody.", voice_id="glos-1")
        self.assertEqual(tts.pending, [])
        consents.grant("glos-1", "wlasciciel")
        created = tts.speak("Klon ze zgoda.", voice_id="glos-1")
        self.assertEqual(len(created), 1)
        consents.revoke("glos-1")
        with self.assertRaises(VoiceConsentError):
            tts.speak("Po cofnieciu zgody.", voice_id="glos-1")
        # Glos systemowy zgody nie wymaga.
        self.assertEqual(len(tts.speak("Glos systemowy.")), 1)

    def test_pusty_tekst_i_zly_tryb_odrzucane(self):
        tts = SystemTts()
        tts.initialize("pl")
        with self.assertRaises(TtsError):
            tts.speak("   ")
        with self.assertRaises(TtsError):
            tts.speak("Tekst.", mode="priorytet")
        with self.assertRaises(TtsError):
            tts.set_language("de")


class TestTtsAndroidStatic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.engine = (KT / "SystemTts.kt").read_text(encoding="utf-8")
        cls.card = (KT / "VoiceCard.kt").read_text(encoding="utf-8")
        cls.main = (KT / "MainActivity.kt").read_text(encoding="utf-8")

    def test_prawdziwy_silnik_systemowy(self):
        self.assertIn("import android.speech.tts.TextToSpeech",
                      self.engine)
        self.assertIn("TextToSpeech(context.applicationContext)",
                      self.engine)
        self.assertIn("UtteranceProgressListener", self.engine)
        self.assertIn("QUEUE_ADD", self.engine)
        self.assertIn("QUEUE_FLUSH", self.engine)
        self.assertIn("engine.stop()", self.engine)
        self.assertIn("tts?.shutdown()", self.engine)

    def test_uczciwe_stany_bledu_i_jezyka(self):
        for token in ("ENGINE_MISSING", "LANGUAGE_MISSING",
                      "LANGUAGE_UNSUPPORTED", "LANG_MISSING_DATA",
                      "LANG_NOT_SUPPORTED", "isLanguageAvailable",
                      'Locale("pl", "PL")', "Locale.ENGLISH"):
            self.assertIn(token, self.engine)

    def test_zgoda_klonu_fail_closed_w_androidzie(self):
        self.assertIn("voiceId != null && !consentGranted",
                      self.engine)
        self.assertIn("state != TtsState.READY", self.engine)

    def test_karta_wpięta_w_modul_glos(self):
        self.assertIn("VoiceCard(language, chatHistory)", self.main)
        self.assertIn("GlosCard(language)", self.card)
        self.assertIn("engine.initialize(context, language)",
                      self.card)
        self.assertIn("engine.setLanguage(language)", self.card)
        self.assertIn("engine.shutdown()", self.card)
        # Przyciski tylko przez wrappery dostepnosci.
        self.assertNotIn("Button(", self.card.replace(
            "A11yButton(", "").replace("A11yOutlinedButton(", ""))

    def test_teksty_tts_w_katalogu_pl_en(self):
        self.assertEqual(validate_catalog(), [])
        keys = [k for k in STRINGS["pl"]
                if k.startswith("karta.glos.tts.")]
        self.assertEqual(len(keys), 14)
        for key in keys:
            self.assertTrue(STRINGS["pl"][key].strip(), key)
            self.assertTrue(STRINGS["en"][key].strip(), key)
            self.assertIn(f'"{key}"', self.card)


if __name__ == "__main__":
    unittest.main()
