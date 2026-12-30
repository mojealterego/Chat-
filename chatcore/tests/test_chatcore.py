import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import catalog
from catalog import MODELS, get_model, ready_models, validate_catalog
from chat import ChatSession, LlamaCppChatAdapter, MockChatEngine, build_prompt
from contracts import CONTRACTS
from manager import ModelError, ModelManager, TokenStore


class CatalogTest(unittest.TestCase):
    def test_catalog_valid(self):
        self.assertEqual(validate_catalog(), [])

    def test_families_present(self):
        fams = {m["family"] for m in MODELS}
        self.assertEqual(fams, {"DeepSeek-R1", "Gemma", "Granite",
                                "Falcon-H1"})

    def test_conditional_not_ready(self):
        ready = {m["id"] for m in ready_models()}
        self.assertIn("granite-4.0-micro", ready)
        self.assertNotIn("falcon-h1-3b", ready)
        self.assertNotIn("gemma-3-4b-it", ready)

    def test_verified_requires_sha(self):
        bad = [dict(get_model("granite-4.0-micro"), verified=True)]
        self.assertTrue(validate_catalog(bad))


class ManagerTest(unittest.TestCase):
    def test_conditional_download_blocked(self):
        with tempfile.TemporaryDirectory() as d:
            mm = ModelManager(d)
            with self.assertRaises(ModelError):
                mm.download_plan("falcon-h1-1.5b", "https://example.invalid/m.gguf")

    def test_resume_plan(self):
        with tempfile.TemporaryDirectory() as d:
            mm = ModelManager(d)
            Path(d, "granite-4.0-micro.gguf.part").write_bytes(b"x" * 100)
            plan = mm.download_plan("granite-4.0-micro", "https://example.invalid/m.gguf")
            self.assertEqual(plan["resume_from"], 100)
            self.assertEqual(plan["headers"]["Range"], "bytes=100-")

    def test_finalize_fail_closed_without_sha(self):
        with tempfile.TemporaryDirectory() as d:
            mm = ModelManager(d)
            Path(d, "granite-4.0-micro.gguf.part").write_bytes(b"GGUF")
            with self.assertRaises(ModelError):
                mm.finalize("granite-4.0-micro")

    def test_finalize_with_sha(self):
        data = b"GGUF-test"
        digest = hashlib.sha256(data).hexdigest()
        orig = get_model("granite-4.0-micro")["sha256"]
        get_model("granite-4.0-micro")["sha256"] = digest
        try:
            with tempfile.TemporaryDirectory() as d:
                mm = ModelManager(d)
                Path(d, "granite-4.0-micro.gguf.part").write_bytes(data)
                self.assertEqual(mm.finalize("granite-4.0-micro")["state"],
                                 "ready")
        finally:
            get_model("granite-4.0-micro")["sha256"] = orig

    def test_token_store_contract(self):
        with self.assertRaises(NotImplementedError):
            TokenStore().get_token()


class ChatTest(unittest.TestCase):
    def test_mock_session(self):
        s = ChatSession()
        a = s.send("Cześć")
        self.assertIn("mock", a)
        self.assertEqual(len(s.history), 2)

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            ChatSession().send("  ")

    def test_stream(self):
        text = "".join(MockChatEngine().stream([], "test"))
        self.assertIn("test", text)

    def test_llama_adapter_refuses_without_model(self):
        with self.assertRaises(RuntimeError):
            LlamaCppChatAdapter().reply([], "hej")

    def test_prompt(self):
        p = build_prompt([{"role": "user", "text": "a"}], "b")
        self.assertIn("Użytkownik: b", p)

    def test_contracts(self):
        self.assertEqual(len(CONTRACTS), 7)


if __name__ == "__main__":
    unittest.main()
