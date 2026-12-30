import copy
import json
import pathlib
import sys
import tempfile
import unittest
import wave
from datetime import date

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import audio
import validator

EXAMPLE = pathlib.Path(__file__).resolve().parents[1] / "examples" / "kreator-narracyjna.json"


def load():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


CLONED_DOC = {
    "ir_version": "1.0",
    "project": {"id": "glos", "title": "Glos", "tier": "tier1_2d"},
    "start_scene": "rozmowa",
    "voices": [{"id": "bohater-klon", "kind": "cloned",
                "speaker": "bohater", "consent_ref": "zgoda-2026-001"}],
    "scenes": [
        {"id": "rozmowa", "kind": "dialogue", "title": "Rozmowa",
         "dialogue": [{"speaker": "bohater", "text": "Mam 3 klucze."}],
         "next": "koniec"},
        {"id": "koniec", "kind": "ending", "title": "Koniec",
         "description": "Cisza."},
    ],
    "assets": [], "logic_nodes": [], "variables": [],
    "provenance": {"ai_assets": [], "created_by": "test"},
}

CONSENT = {"consents": [{
    "voice_id": "bohater-klon", "owner": "osoba-testowa",
    "scopes": ["synthesis", "cloning"], "granted_at": "2026-01-01",
    "expires_at": "2027-01-01", "revoked": False,
    "proof_ref": "zgoda-2026-001"}]}


class TestNormalizePl(unittest.TestCase):
    def test_numbers(self):
        self.assertEqual(audio.number_to_words_pl(0), "zero")
        self.assertEqual(audio.number_to_words_pl(21), "dwadzieścia jeden")
        self.assertEqual(audio.number_to_words_pl(112), "sto dwanaście")
        self.assertEqual(audio.number_to_words_pl(1000), "tysiąc")
        self.assertEqual(audio.number_to_words_pl(2000), "dwa tysiące")
        self.assertEqual(audio.number_to_words_pl(5000), "pięć tysięcy")
        self.assertEqual(audio.number_to_words_pl(12000), "dwanaście tysięcy")
        self.assertEqual(audio.number_to_words_pl(2026),
                         "dwa tysiące dwadzieścia sześć")
        self.assertEqual(audio.number_to_words_pl(-3), "minus trzy")

    def test_sentence(self):
        out = audio.normalize_pl(
            "Spotkanie o 12:30, np. 3,5 km stąd — koszt 1 250 zł, "
            "czyli 50% budżetu.")
        self.assertIn("dwanaście trzydzieści", out)
        self.assertIn("na przykład trzy przecinek pięć kilometrów", out)
        self.assertIn("tysiąc dwieście pięćdziesiąt złotych", out)
        self.assertIn("pięćdziesiąt procent", out)
        self.assertNotRegex(out, r"\d")

    def test_date_and_abbreviations(self):
        out = audio.normalize_pl("Data: 2026-12-30, godz. 9:05, dr Kowalski itd.")
        self.assertIn("trzydzieści grudnia dwa tysiące dwadzieścia sześć", out)
        self.assertIn("godzina dziewięć zero pięć", out)
        self.assertIn("doktor Kowalski i tak dalej", out)

    def test_chunks(self):
        text = ". ".join(["Zdanie numer jeden o latarni"] * 12) + "."
        chunks = audio.split_chunks(text, max_chars=80)
        self.assertTrue(all(len(c) <= 80 for c in chunks))
        self.assertGreater(len(chunks), 1)


class TestQueueAndMock(unittest.TestCase):
    def test_queue_from_example(self):
        queue = audio.dialogue_queue(load())
        self.assertGreaterEqual(len(queue), 3)
        self.assertTrue(all(q["voice_id"] == audio.DEFAULT_VOICE
                            for q in queue))
        self.assertTrue(all(q["chunks"] for q in queue))

    def test_queue_dialogue_field_and_choices(self):
        queue = audio.dialogue_queue(CLONED_DOC)
        self.assertEqual(queue[0]["voice_id"], "bohater-klon")
        self.assertEqual(queue[0]["normalized"], "Mam trzy klucze.")
        with_choices = audio.dialogue_queue(load(), include_choices=True)
        self.assertGreater(len(with_choices),
                           len(audio.dialogue_queue(load())))

    def test_mock_synth_manifest_and_wav(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = audio.synthesize_queue(load(), tmp)
            self.assertTrue(manifest["placeholder"])
            self.assertGreater(manifest["total_est_seconds"], 0)
            first = manifest["items"][0]
            self.assertFalse(first["ai_generated"])
            with wave.open(str(pathlib.Path(tmp) / first["file"])) as wav:
                self.assertEqual(wav.getframerate(), audio.SAMPLE_RATE)
                self.assertGreater(wav.getnframes(), 0)
            again = audio.synthesize_queue(load(), tmp)
            self.assertTrue(all(i["cached"] for i in again["items"]))


class TestConsents(unittest.TestCase):
    def test_synthetic_needs_no_consent(self):
        ok, _ = audio.validate_consent(None, audio.DEFAULT_VOICE)
        self.assertTrue(ok)

    def test_cloned_fail_closed_without_registry(self):
        ok, reason = audio.validate_consent(None, "bohater-klon",
                                            doc=CLONED_DOC)
        self.assertFalse(ok)
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(audio.AudioError):
                audio.synthesize_queue(CLONED_DOC, tmp)
            self.assertEqual(list(pathlib.Path(tmp).glob("*.wav")), [])

    def test_consent_scope_expiry_revoked(self):
        today = date(2026, 6, 1)
        ok, _ = audio.validate_consent(CONSENT, "bohater-klon",
                                       purpose="cloning", doc=CLONED_DOC,
                                       today=today)
        self.assertTrue(ok)
        ok, _ = audio.validate_consent(CONSENT, "bohater-klon",
                                       purpose="commercial", doc=CLONED_DOC,
                                       today=today)
        self.assertFalse(ok)
        ok, _ = audio.validate_consent(CONSENT, "bohater-klon",
                                       doc=CLONED_DOC,
                                       today=date(2028, 1, 1))
        self.assertFalse(ok)
        revoked = copy.deepcopy(CONSENT)
        revoked["consents"][0]["revoked"] = True
        ok, _ = audio.validate_consent(revoked, "bohater-klon",
                                       doc=CLONED_DOC, today=today)
        self.assertFalse(ok)

    def test_synth_with_consent(self):
        with tempfile.TemporaryDirectory() as tmp:
            manifest = audio.synthesize_queue(CLONED_DOC, tmp,
                                              registry=CONSENT)
            self.assertEqual(len(manifest["items"]), 2)


class TestAdaptersAndValidator(unittest.TestCase):
    def test_adapters_blocked_before_intake(self):
        for cls in audio.ADAPTERS.values():
            with tempfile.TemporaryDirectory() as tmp:
                with self.assertRaises(audio.AudioError):
                    cls().synthesize("tekst", "glos",
                                     pathlib.Path(tmp) / "x.wav")
        self.assertTrue(audio.PiperAdapter.external_process_only)

    def test_validator_voices(self):
        self.assertTrue(validator.validate(CLONED_DOC).ok)
        bad = copy.deepcopy(CLONED_DOC)
        del bad["voices"][0]["consent_ref"]
        self.assertFalse(validator.validate(bad).ok)
        bad2 = copy.deepcopy(CLONED_DOC)
        bad2["scenes"][0]["dialogue"][0]["voice_id"] = "nie-ma"
        self.assertFalse(validator.validate(bad2).ok)


if __name__ == "__main__":
    unittest.main()
