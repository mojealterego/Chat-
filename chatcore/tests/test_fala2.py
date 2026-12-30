#!/usr/bin/env python3
"""Testy modułów fali 2: MCP klient+mock, RAG/pamięć, głos STT/TTS."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
from chatcore.mcp import McpClient, McpError, MockMcpServer
from chatcore.rag import MemoryStore, RagIndex, chunk_text, embed
from chatcore.voice import (ConsentRegistry, MockVoiceEngine,
                            VoiceConsentError, wav_info)


class TestMcp(unittest.TestCase):
    def setUp(self):
        server = MockMcpServer("test-mcp")

        @server.tool("echo", "zwraca tekst")
        def echo(text=""):
            return text.upper()

        @server.tool("boom", "zawsze błąd")
        def boom():
            raise RuntimeError("awaria narzędzia")

        self.client = McpClient(server.transport())

    def test_handshake_and_tools(self):
        self.client.initialize()
        self.assertEqual(self.client.server_info["name"], "test-mcp")
        names = [t["name"] for t in self.client.list_tools()]
        self.assertEqual(names, ["boom", "echo"])

    def test_call_tool(self):
        result = self.client.call_tool("echo", {"text": "cześć"})
        self.assertEqual(result["content"][0]["text"], "CZEŚĆ")

    def test_unknown_tool_blocked_client_side(self):
        with self.assertRaises(McpError):
            self.client.call_tool("nie-ma", {})

    def test_tool_error_is_mcp_error(self):
        with self.assertRaises(McpError):
            self.client.call_tool("boom", {})


class TestRag(unittest.TestCase):
    def setUp(self):
        self.idx = RagIndex()
        self.idx.add_document("foto", "Fotografia w Cieszynie: wystawy "
                              "Cieszyńskiego Towarzystwa Fotograficznego.")
        self.idx.add_document("gry", "Game Builder eksportuje gry do "
                              "Godota i paczki oxg offline.")

    def test_search_ranks_relevant_first(self):
        hits = self.idx.search("wystawa fotografii Cieszyn")
        self.assertEqual(hits[0]["doc_id"], "foto")
        self.assertGreater(hits[0]["score"], hits[1]["score"])

    def test_diacritics_folded(self):
        hits = self.idx.search("cieszyńskiego towarzystwa")
        self.assertEqual(hits[0]["doc_id"], "foto")

    def test_replace_and_remove(self):
        self.idx.add_document("foto", "Zupełnie inny tekst o gotowaniu.")
        self.assertEqual(self.idx.search("gotowaniu")[0]["doc_id"], "foto")
        self.idx.remove_document("gry")
        self.assertTrue(all(h["doc_id"] != "gry"
                            for h in self.idx.search("gry Godot")))

    def test_save_load_roundtrip(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "idx.json")
            self.idx.save(path)
            loaded = RagIndex.load(path)
            self.assertEqual(len(loaded), len(self.idx))
            self.assertEqual(loaded.search("Godot oxg")[0]["doc_id"], "gry")

    def test_chunking_and_embed_norm(self):
        chunks = chunk_text("Zdanie. " * 200)
        self.assertGreater(len(chunks), 1)
        vec = embed("test embeddingu")
        self.assertAlmostEqual(sum(v * v for v in vec), 1.0, places=5)

    def test_memory_store(self):
        mem = MemoryStore()
        mem_id = mem.remember("Andrzej buduje Chat+ i Game Buildera")
        mem.remember("Pogoda w Cieszynie bywa wietrzna")
        self.assertIn("Chat+", mem.recall("co buduje Andrzej")[0]["text"])
        mem.forget(mem_id)
        self.assertNotIn("Chat+", mem.recall("Chat+")[0]["text"])


class TestVoice(unittest.TestCase):
    def test_synthesize_and_transcribe_mock(self):
        engine = MockVoiceEngine()
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "a.wav")
            info = engine.synthesize("Dzień dobry, tu Chat plus.", path)
            self.assertEqual(info["sample_rate"], 16000)
            self.assertGreater(info["seconds"], 0)
            text = engine.transcribe(path)
            self.assertIn("mock-stt", text)

    def test_clone_requires_consent(self):
        consents = ConsentRegistry()
        engine = MockVoiceEngine(consents)
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "a.wav")
            with self.assertRaises(VoiceConsentError):
                engine.synthesize("tekst", path, voice_id="glos-x")
            consents.grant("glos-x", owner="Andrzej")
            engine.synthesize("tekst", path, voice_id="glos-x")
            consents.revoke("glos-x")
            with self.assertRaises(VoiceConsentError):
                engine.synthesize("tekst", path, voice_id="glos-x")

    def test_wav_validation(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "x.wav")
            with open(path, "wb") as f:
                f.write(b"to nie jest wav")
            with self.assertRaises(ValueError):
                wav_info(path)
            with self.assertRaises(ValueError):
                MockVoiceEngine().transcribe(path)


if __name__ == "__main__":
    unittest.main()
