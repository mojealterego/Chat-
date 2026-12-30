"""Menedzer modeli: logika pobierania + audyt statyczny Androida."""
import copy
import hashlib
import tempfile
import unittest
from pathlib import Path

from chatcore.catalog import MODELS, get_model
from chatcore.manager import (DownloadSession, InMemoryTokenStore,
                              ModelError, ModelManager, download_blocker)

ROOT = Path(__file__).resolve().parents[2]
PKG = (ROOT / "gamebuilder/android/app/src/main/java/pl/mojealterego"
       "/chatplus/gamebuilder")


def ready_model(payload=b"GGUF-fake-weights"):
    model = copy.deepcopy(get_model("granite-4.0-micro"))
    model["sha256"] = hashlib.sha256(payload).hexdigest()
    model["intake"].update(status="gotowy-do-pobrania",
                           source_repo="ibm-granite/test",
                           file_name="granite.gguf",
                           size_bytes=len(payload))
    return model, payload


class TestBlocker(unittest.TestCase):
    def test_all_catalog_models_blocked_before_intake(self):
        for model in MODELS:
            self.assertIsNotNone(download_blocker(model), model["id"])

    def test_conditional_blocked_first(self):
        self.assertIn("warunkowy",
                      download_blocker(get_model("gemma-3-1b-it")))

    def test_granite_blocked_by_intake_status(self):
        self.assertIn("intake",
                      download_blocker(get_model("granite-4.0-micro")))

    def test_ready_after_full_intake(self):
        model, _ = ready_model()
        self.assertIsNone(download_blocker(model))


class TestDownloadSession(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.manager = ModelManager(self.tmp.name)
        self.model, self.payload = ready_model()
        # podmien wpis katalogu na czas testu
        self.orig = get_model("granite-4.0-micro")
        self.saved = copy.deepcopy(self.orig)
        self.orig.update(self.model)

    def tearDown(self):
        self.orig.clear()
        self.orig.update(self.saved)
        self.tmp.cleanup()

    def test_resume_append_and_finish(self):
        session = DownloadSession(self.manager, "granite-4.0-micro")
        plan = session.plan("https://example.invalid/m.gguf",
                            token="sekret-testowy")
        self.assertEqual(plan["headers"]["Authorization"],
                         "Bearer sekret-testowy")
        self.assertNotIn("Range", plan["headers"])
        session.append(self.payload[:5], at_offset=0)
        session.cancel()
        with self.assertRaises(ModelError):
            session.append(self.payload[5:], at_offset=5)
        resumed = DownloadSession(self.manager, "granite-4.0-micro")
        self.assertEqual(resumed.plan("u")["headers"]["Range"],
                         "bytes=5-")
        progress = resumed.append(self.payload[5:], at_offset=5)
        self.assertTrue(progress["complete"])
        self.assertEqual(resumed.finish()["state"], "ready")

    def test_wrong_offset_and_oversize_rejected(self):
        session = DownloadSession(self.manager, "granite-4.0-micro")
        with self.assertRaises(ModelError):
            session.append(b"x", at_offset=3)
        with self.assertRaises(ModelError):
            session.append(self.payload + b"x", at_offset=0)

    def test_bad_hash_not_promoted(self):
        session = DownloadSession(self.manager, "granite-4.0-micro")
        session.append(b"X" * len(self.payload), at_offset=0)
        with self.assertRaises(ModelError):
            session.finish()
        self.assertEqual(
            self.manager.status("granite-4.0-micro")["state"], "partial")
        session.discard_partial()
        self.assertEqual(
            self.manager.status("granite-4.0-micro")["state"], "absent")

    def test_token_store_never_repr_value(self):
        store = InMemoryTokenStore()
        store.set_token("sekret-testowy")
        self.assertNotIn("sekret", repr(store))
        store.clear()
        self.assertIsNone(store.get_token())


class TestAndroidAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.manager_kt = (PKG / "ModelManager.kt").read_text()
        cls.card_kt = (PKG / "ModelsCard.kt").read_text()

    def test_catalog_ids_mirror_python(self):
        for model in MODELS:
            self.assertIn(f'"{model["id"]}"', self.manager_kt)

    def test_keystore_token_contract(self):
        for needle in ("AndroidKeyStore", "chatplus_hf_token",
                       "AES/GCM/NoPadding", "hf_token.enc",
                       "token=***"):
            self.assertIn(needle, self.manager_kt)

    def test_resumable_fail_closed_contract(self):
        for needle in ('"Range", "bytes=$offset-"', ".gguf.part",
                       "downloadBlockerKey", "verifyAndPromote",
                       "SHA-256", "FileOutputStream(part, offset > 0)"):
            self.assertIn(needle, self.manager_kt)
        self.assertIn("enabled = blocker == null", self.card_kt)

    def test_no_weights_downloaded_by_default(self):
        # wszystkie wpisy katalogu Kotlina bez SHA-256 (null domyslnie)
        self.assertNotIn('sha256 = "', self.manager_kt)


if __name__ == "__main__":
    unittest.main()
