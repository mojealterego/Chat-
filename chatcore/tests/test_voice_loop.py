"""Pętla głosowa czatu: STT -> historia czatu -> TTS.

Logika: chatcore/voice_loop.py na prawdziwych modelach STT/TTS
systemowych (stt_system.py/tts_system.py) i obecnym silniku czatu
(mock fail-closed, jawnie oznaczony). Android: VoiceCard.kt
współdzieli historię czatu z MainActivity/AppChatCards
(chatExchange/lastAssistantText). Kompilacja Kotlin i zachowanie
na telefonie czekają na przebudowę APK i test na urządzeniu —
tu audyt statyczny, bez udawania, że przeszły.
"""
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from chatcore.i18n import STRINGS, validate_catalog
from chatcore.stt_system import STATE_IDLE, SystemStt
from chatcore.tts_system import (
    LANG_MISSING_DATA, LANG_OK, STATE_READY, SystemTts, TtsError)
from chatcore.voice_loop import (
    VoiceLoop, VoiceLoopError, last_assistant_text)

ROOT = pathlib.Path(__file__).resolve().parents[2]
KT = (ROOT / "gamebuilder/android/app/src/main/java/pl/mojealterego"
      "/chatplus/gamebuilder")


def loop_with_final(text="Jaka jest pogoda w Cieszynie?",
                    language="pl"):
    """Pętla po prawdziwej sesji STT (model) z wynikiem końcowym."""
    stt = SystemStt()
    stt.start(language)
    stt.on_partial(text[:6])
    assert stt.on_final(text) == STATE_IDLE
    tts = SystemTts()
    tts.initialize(language)
    return VoiceLoop(stt=stt, tts=tts)


class TestVoiceLoopSend(unittest.TestCase):
    def test_wynik_stt_wysylany_do_wspolnej_historii(self):
        loop = loop_with_final()
        user, assistant = loop.send_transcript()
        self.assertEqual(
            user, {"role": "user",
                   "text": "Jaka jest pogoda w Cieszynie?"})
        self.assertEqual(assistant["role"], "assistant")
        # Odpowiedź obecnego silnika: mock jawnie oznaczony,
        # nie udaje inferencji GGUF.
        self.assertEqual(loop.engine_name, "mock")
        self.assertIn("[mock, tura 1]", assistant["text"])
        self.assertIn("modelu GGUF", assistant["text"])
        self.assertEqual(loop.history, [user, assistant])

    def test_edytowany_tekst_ma_pierwszenstwo_i_jest_przycinany(self):
        loop = loop_with_final("surowy wynik rozpoznawania")
        user, _ = loop.send_transcript("  poprawiona wiadomosc  ")
        self.assertEqual(user["text"], "poprawiona wiadomosc")

    def test_pusty_tekst_odrzucany_historia_bez_zmian(self):
        loop = loop_with_final()
        loop.send_transcript()
        before = list(loop.history)
        for empty in ("", "   ", "\n\t"):
            with self.assertRaises(VoiceLoopError):
                loop.send_transcript(empty)
        self.assertFalse(loop.can_send("  "))
        self.assertEqual(loop.history, before)
        fresh = VoiceLoop()
        self.assertFalse(fresh.can_send())
        with self.assertRaises(VoiceLoopError):
            fresh.send_transcript()

    def test_kolejne_tury_numerowane_z_historii(self):
        loop = loop_with_final("Pierwsze pytanie")
        loop.send_transcript()
        _, second = loop.send_transcript("Drugie pytanie")
        self.assertIn("[mock, tura 2]", second["text"])
        self.assertEqual(
            [m["role"] for m in loop.history],
            ["user", "assistant", "user", "assistant"])

    def test_historia_wspoldzielona_z_czatem_tekstowym(self):
        # Historia zaczęta w module Czat; głos dopisuje się do niej.
        history = [
            {"role": "user", "text": "Czesc"},
            {"role": "assistant", "text": "[mock, tura 1] Czesc."},
        ]
        loop = loop_with_final("A teraz glosem")
        loop.history = history
        _, assistant = loop.send_transcript()
        self.assertIn("[mock, tura 2]", assistant["text"])
        self.assertEqual(len(history), 4)
        self.assertEqual(history[2]["text"], "A teraz glosem")


class TestVoiceLoopSpeak(unittest.TestCase):
    def test_odsluch_ostatniej_odpowiedzi_i_stop(self):
        loop = loop_with_final()
        _, assistant = loop.send_transcript()
        created = loop.speak_last_answer("pl")
        self.assertEqual(loop.tts.state, STATE_READY)
        # Fragmenty TTS składają się na odpowiedź (dzielenie po
        # zdaniach może wstawić spację przed znakiem cudzysłowu).
        self.assertEqual(
            " ".join(u.text for u in created).replace(" ”", "”"),
            assistant["text"])
        self.assertTrue(all(u.language == "pl" for u in created))
        self.assertEqual(len(loop.tts.pending), len(created))
        self.assertEqual(loop.stop_speaking(), len(created))
        self.assertEqual(loop.tts.pending, [])

    def test_ostatnia_odpowiedz_mimo_pozniejszej_wiadomosci(self):
        history = [
            {"role": "assistant", "text": "starsza odpowiedz"},
            {"role": "user", "text": "pytanie"},
            {"role": "assistant", "text": "  najnowsza odpowiedz  "},
            {"role": "user", "text": "jeszcze bez odpowiedzi"},
            {"role": "assistant", "text": "   "},
        ]
        self.assertEqual(last_assistant_text(history),
                         "najnowsza odpowiedz")
        self.assertIsNone(last_assistant_text([]))
        self.assertIsNone(last_assistant_text(
            [{"role": "user", "text": "samo pytanie"}]))

    def test_brak_odpowiedzi_nic_nie_mowi(self):
        loop = loop_with_final()
        loop.tts.initialize("pl")
        with self.assertRaises(VoiceLoopError):
            loop.speak_last_answer("pl")
        self.assertEqual(loop.tts.pending, [])

    def test_jezyk_z_ustawien_pl_en(self):
        loop = loop_with_final("Hello there", language="en")
        loop.send_transcript()
        created = loop.speak_last_answer("en")
        self.assertEqual(loop.tts.language, "en")
        self.assertTrue(all(u.language == "en" for u in created))
        # Zmiana ustawień na PL przełącza silnik przed wypowiedzią.
        created_pl = loop.speak_last_answer("pl")
        self.assertEqual(loop.tts.language, "pl")
        self.assertTrue(all(u.language == "pl" for u in created_pl))

    def test_niegotowy_tts_fail_closed(self):
        tts = SystemTts(language_support={
            "pl": LANG_MISSING_DATA, "en": LANG_OK})
        loop = loop_with_final()
        loop.tts = tts
        loop.send_transcript()
        tts.initialize("en")
        # Ustawienia PL bez danych językowych: błąd, kolejka pusta.
        with self.assertRaises(TtsError):
            loop.speak_last_answer("pl")
        self.assertEqual(tts.pending, [])

    def test_flush_przerywa_poprzednia_wypowiedz(self):
        loop = loop_with_final()
        loop.send_transcript()
        first = loop.speak_last_answer("pl")
        second = loop.speak_last_answer("pl")
        self.assertTrue(all(u.status == "stopped" for u in first))
        self.assertEqual(
            [u.utterance_id for u in loop.tts.pending],
            [u.utterance_id for u in second])


class TestVoiceLoopAndroidStatic(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.card = (KT / "VoiceCard.kt").read_text(encoding="utf-8")
        cls.main = (KT / "MainActivity.kt").read_text(encoding="utf-8")
        cls.chat = (KT / "AppChatCards.kt").read_text(encoding="utf-8")
        cls.engine = (KT / "ModelEngine.kt").read_text(encoding="utf-8")
        cls.ui = (KT / "UiCommon.kt").read_text(encoding="utf-8")

    def test_wspolna_historia_z_main_activity(self):
        self.assertIn("VoiceCard(language, chatHistory)", self.main)
        self.assertIn("store.append(messages)", self.main)
        self.assertIn(
            "history: List<ChatMessage>,\n"
            "    onAppend: (List<ChatMessage>) -> Unit", self.card)
        self.assertIn(
            "SystemSttCard(language, history, onAppend)", self.card)
        self.assertIn("SystemTtsCard(language, history)", self.card)

    def test_wysylka_tym_samym_helperem_co_czat(self):
        self.assertIn("internal fun chatExchange(", self.chat)
        self.assertIn("chatExchange(history, input)", self.chat)
        self.assertIn("chatExchange(history, transcript)", self.card)
        self.assertIn("onAppend(messages)", self.card)
        self.assertIn('ChatMessage("user", text)', self.chat)
        self.assertIn('ChatMessage("assistant", answer)', self.chat)
        # Pusty tekst: nic nie dopisujemy; w trakcie słuchania
        # przycisk wysyłki zablokowany.
        self.assertIn("if (text.isEmpty()) return emptyList()",
                      self.chat)
        self.assertIn("transcript.isNotBlank()", self.card)
        self.assertIn("state != SttState.LISTENING", self.card)

    def test_mock_uczciwy_i_tury_z_historii(self):
        self.assertIn("[mock, tura $turns]", self.engine)
        self.assertIn('count { it.startsWith("Użytkownik:") }',
                      self.engine)
        # Opis pętli mówi wprost o mocku bez wag GGUF (PL i EN).
        self.assertIn("mock fail-closed bez wag GGUF",
                      STRINGS["pl"]["karta.glos.petla.opis"])
        self.assertIn("fail-closed mock without GGUF weights",
                      STRINGS["en"]["karta.glos.petla.opis"])

    def test_odsluch_ostatniej_odpowiedzi_i_stop(self):
        self.assertIn("internal fun lastAssistantText(", self.chat)
        self.assertIn("lastAssistantText(history)", self.card)
        self.assertIn("engine.speak(\n                                answer, flush = true)",
                      self.card)
        self.assertIn("enabled = lastAnswer != null", self.card)
        self.assertIn("queued > 0", self.card)
        # Stop przy odsłuchu i przy Powiedz zatrzymuje ten sam silnik.
        self.assertGreaterEqual(self.card.count("engine.stop()"), 2)
        # Język TTS podąża za ustawieniami PL/EN.
        self.assertIn("engine.setLanguage(language)", self.card)

    def test_uprawnienie_tylko_po_sluchaj_i_bez_nagrywania(self):
        # Wysyłka/odsłuch nie proszą o mikrofon; launch tylko
        # w obsłudze przycisku Słuchaj (audyt szczegółowy w
        # test_stt_system.py).
        self.assertEqual(
            self.card.count("permissionLauncher.launch("), 1)
        for forbidden in ("MediaRecorder", "AudioRecord",
                          "FileOutputStream", "writeBytes"):
            self.assertNotIn(forbidden, self.card)

    def test_talkback_wrappery_naglowki_live_region(self):
        self.assertNotIn("Button(", self.card.replace(
            "A11yButton(", "").replace("A11yOutlinedButton(", ""))
        self.assertIn("enabled: Boolean = true", self.ui)
        self.assertGreaterEqual(self.card.count("heading()"), 4)
        self.assertGreaterEqual(
            self.card.count("liveRegion = LiveRegionMode.Polite"), 4)
        self.assertIn(
            'contentDescription =\n                    tr(language, "karta.glos.petla.wyslij")',
            self.card)
        self.assertIn(
            'tr(language, "karta.glos.petla.odsluchaj")', self.card)

    def test_teksty_petli_w_katalogu_pl_en(self):
        self.assertEqual(validate_catalog(), [])
        self.assertEqual(len(STRINGS["pl"]), 344)
        self.assertEqual(len(STRINGS["en"]), 344)
        keys = [k for k in STRINGS["pl"]
                if k.startswith("karta.glos.petla.")]
        self.assertEqual(len(keys), 10)
        for key in keys:
            self.assertTrue(STRINGS["pl"][key].strip(), key)
            self.assertTrue(STRINGS["en"][key].strip(), key)
            self.assertIn(f'"{key}"', self.card)


if __name__ == "__main__":
    unittest.main()
