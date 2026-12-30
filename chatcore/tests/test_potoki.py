"""Testy potoków foto/wideo/głosu (własne zamienniki, cd.)."""
import json
import struct
import sys
import tempfile
import unittest
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from chatcore.photo import EditOp
from chatcore.photo_pipeline import (PRESETS, PhotoPipeline, apply_preset,
                                     export_plan, validate_pipeline_ops)
from chatcore.video import VideoTimeline
from chatcore.video_pipeline import (Cue, VideoPipeline, cues_from_srt,
                                     cues_to_srt, validate_cues)
from chatcore.voice import ConsentRegistry, VoiceConsentError
from chatcore.voice_pipeline import VoicePipeline


class TestFotoPotok(unittest.TestCase):
    def test_presety_niedestrukcyjne_i_walidne(self):
        for name in PRESETS:
            recipe = apply_preset("IMG_1.jpg", name)
            self.assertFalse(recipe.destructive)
            self.assertEqual(validate_pipeline_ops(recipe.ops), [])

    def test_nieznany_preset_i_zakres(self):
        with self.assertRaises(ValueError):
            apply_preset("a.jpg", "nie-ma")
        errors = validate_pipeline_ops(
            [EditOp("exposure", {"ev": 9.0}),
             EditOp("white_balance", {"kelvin": 100})])
        self.assertEqual(len(errors), 2)

    def test_eksport_bez_gps_sidecar(self):
        recipe = apply_preset("zdjecie.jpg", "portret")
        plan = export_plan(recipe, exif={"make": "Sony",
                                         "gps_lat": 49.7, "gps_lon": 18.6})
        self.assertTrue(plan.gps_removed)
        self.assertNotIn("gps_lat", plan.exif)
        self.assertEqual(plan.target, "zdjecie_export.jpg")
        sidecar = json.loads(plan.sidecar_json())
        self.assertFalse(sidecar["destructive"])
        self.assertEqual(sidecar["plan_sha256"], plan.sha256())
        self.assertEqual(sidecar["ops"][-1]["name"], "export")

    def test_kolejka_wiele_zrodel_dedup(self):
        pipe = PhotoPipeline()
        pipe.enqueue(["a.jpg", "b.jpg", "a.jpg"], "krajobraz")
        seen = []
        result = pipe.run(seen.append)
        self.assertEqual(result["done"], 2)      # duplikat zdeduplikowany
        self.assertEqual(result["failed"], 0)
        self.assertEqual(len(seen), 2)
        self.assertTrue(all(p.gps_removed for p in seen))


def _pipe() -> VideoPipeline:
    pipe = VideoPipeline(VideoTimeline(title="Test montażu"))
    pipe.append_shot("a.mp4", 0.0, 4.0, "wstęp")
    pipe.append_shot("b.mp4", 2.0, 6.0, "rozwinięcie")
    pipe.append_shot("c.mp4", 0.0, 2.0, "finał")
    return pipe


class TestWideoPotok(unittest.TestCase):
    def test_append_ripple_bez_luk(self):
        pipe = _pipe()
        self.assertEqual(pipe.timeline.duration_s, 10.0)
        self.assertEqual(pipe.timeline.gaps(), [])
        self.assertEqual(pipe.validate(), [])

    def test_trim_i_remove_ripple(self):
        pipe = _pipe()
        pipe.trim(0, head_s=1.0)
        self.assertEqual(pipe.timeline.duration_s, 9.0)
        self.assertEqual(pipe.timeline.gaps(), [])
        pipe.remove_ripple(1)
        self.assertEqual(pipe.timeline.duration_s, 5.0)
        with self.assertRaises(ValueError):
            pipe.trim(0, head_s=99.0)

    def test_napisy_walidacja_i_srt_roundtrip(self):
        pipe = _pipe()
        pipe.add_cue(0.5, 2.5, "Dzień dobry, Cieszyn.")
        pipe.add_cue(3.0, 5.0, "Drugi napis.")
        srt = cues_to_srt(pipe.cues)
        back = cues_from_srt(srt)
        self.assertEqual([(c.start_s, c.end_s, c.text) for c in back],
                         [(0.5, 2.5, "Dzień dobry, Cieszyn."),
                          (3.0, 5.0, "Drugi napis.")])
        self.assertTrue(validate_cues([Cue(0.0, 1.0, "x" * 60)]))  # cps
        with self.assertRaises(ValueError):
            pipe.add_cue(1.0, 2.0, "nachodzi")

    def test_pakiet_eksportu_i_json_roundtrip(self):
        pipe = _pipe()
        pipe.add_cue(0.5, 2.5, "Napis.")
        bundle = pipe.export_bundle()
        self.assertEqual(sorted(bundle),
                         ["Test_monta_u.edl", "Test_monta_u.json",
                          "Test_monta_u.srt"])
        restored = VideoPipeline.from_json(bundle["Test_monta_u.json"])
        self.assertEqual(restored.timeline.duration_s, 10.0)
        self.assertEqual(len(restored.cues), 1)
        pipe.add_cue(20.0, 22.0, "poza osią")
        with self.assertRaises(ValueError):
            pipe.export_bundle()               # fail-closed


def _wav(path: Path, seconds: float = 0.5) -> str:
    rate = 16000
    frames = int(seconds * rate)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(struct.pack("<%dh" % frames, *([0] * frames)))
    return str(path)


class TestGlosPotok(unittest.TestCase):
    def test_tts_normalizacja_pl_i_manifest(self):
        with tempfile.TemporaryDirectory() as tmp:
            pipe = VoicePipeline()
            job = pipe.enqueue_tts("Spotkanie o 12:30, koszt 250 zł.")
            self.assertIn("dwanaście trzydzieści", job.normalized)
            manifest = pipe.run(tmp)
            self.assertEqual(manifest["done"], 1)
            result = manifest["jobs"][0]["result"]
            self.assertEqual(len(result["sha256"]), 64)
            self.assertTrue(Path(result["wav"]).exists())

    def test_klon_bez_zgody_nie_powstaje(self):
        pipe = VoicePipeline()
        with self.assertRaises(VoiceConsentError):
            pipe.enqueue_tts("Cześć", voice_id="glos-andrzeja")
        self.assertEqual(pipe.jobs, [])        # fail-closed przed kolejką
        pipe.consents.grant("glos-andrzeja", "Andrzej")
        pipe.enqueue_tts("Cześć", voice_id="glos-andrzeja")
        self.assertEqual(len(pipe.jobs), 1)

    def test_stt_i_dedup(self):
        with tempfile.TemporaryDirectory() as tmp:
            wav = _wav(Path(tmp) / "in.wav")
            pipe = VoicePipeline()
            pipe.enqueue_stt(wav)
            pipe.enqueue_stt(wav)              # duplikat
            pipe.enqueue_tts("Raz.")
            pipe.enqueue_tts("Raz.")           # duplikat
            manifest = pipe.run(tmp)
            self.assertEqual(manifest["total"], 2)
            self.assertEqual(manifest["done"], 2)
            self.assertIn("mock-stt",
                          manifest["jobs"][0]["result"]["transcript"])


if __name__ == "__main__":
    unittest.main()
