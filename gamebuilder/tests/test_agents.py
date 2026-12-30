import hashlib
import json
import pathlib
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from validator import validate  # noqa: E402
from gamebuilder.agents import (  # noqa: E402
    AgentLoop, LlamaCppEngine, MockLlmEngine, ModelSpec, ROLES,
    verify_gguf)
from gamebuilder.agents.grammar import extract_json_ir, OutputError  # noqa: E402


class AgentLoopTests(unittest.TestCase):
    def test_pipeline_on_mock_gives_valid_ir(self):
        result = AgentLoop(MockLlmEngine()).run_pipeline(
            "Platformowka o latarni morskiej")
        self.assertTrue(result.ok, result.attempts)
        self.assertEqual(validate(result.doc).errors, [])
        kinds = {s["kind"] for s in result.doc["scenes"]}
        self.assertIn("ending", kinds)
        self.assertIn("dialogue", kinds)          # narracja dolozyla
        self.assertTrue(result.doc["logic_nodes"])  # mechanika dolozyla
        roles_used = [a.role_id for a in result.attempts]
        self.assertEqual(roles_used,
                         ["director", "mechanics", "narrative", "qa"])

    def test_bad_output_then_repair(self):
        # Model najpierw zwraca tekst, potem dokument ze slepa uliczka;
        # petla odrzuca oba i dopiero poprawka przechodzi walidator.
        broken = {
            "ir_version": "1.0",
            "project": {"id": "x", "title": "X", "tier": "tier1_2d"},
            "start_scene": "menu",
            "scenes": [
                {"id": "menu", "kind": "menu", "title": "Menu",
                 "next": "pulapka"},
                {"id": "pulapka", "kind": "level", "title": "Pulapka"},
            ],
        }
        engine = MockLlmEngine(scripted=[
            "Oto Twoja gra, milej zabawy!",
            json.dumps(broken),
        ])  # trzecia proba: mock naprawia wg bledow walidatora
        result = AgentLoop(engine, max_attempts=3).run_role(
            "director", "gra testowa")
        self.assertTrue(result.ok, result.attempts)
        self.assertEqual(len(result.attempts), 3)
        self.assertTrue(result.attempts[0].errors)
        self.assertTrue(any("slepa uliczka" in e
                            for e in result.attempts[1].errors))
        self.assertEqual(validate(result.doc).errors, [])

    def test_loop_fails_closed_after_max_attempts(self):
        engine = MockLlmEngine(scripted=["nie json"] * 3)
        result = AgentLoop(engine, max_attempts=3).run_role(
            "director", "gra")
        self.assertFalse(result.ok)
        self.assertIsNone(result.doc)

    def test_roles_contracts(self):
        self.assertEqual(set(ROLES),
                         {"director", "mechanics", "narrative", "qa"})
        for role in ROLES.values():
            self.assertIn("JSON IR", role.system_prompt)
            self.assertTrue(role.output_contract)

    def test_extract_rejects_prose(self):
        with self.assertRaises(OutputError):
            extract_json_ir("jasne, oto JSON: {} dziekuje")
        self.assertEqual(extract_json_ir('```json\n{"a": 1}\n```'),
                         {"a": 1})


class ModelContractTests(unittest.TestCase):
    def _fake_gguf(self, tmp, data=b"GGUF" + b"\0" * 2048):
        path = pathlib.Path(tmp) / "model.gguf"
        path.write_bytes(data)
        return path, hashlib.sha256(data).hexdigest()

    def test_verify_gguf_ok_and_mismatch(self):
        with tempfile.TemporaryDirectory() as tmp:
            path, sha = self._fake_gguf(tmp)
            spec = ModelSpec("test", str(path), sha, "Apache-2.0")
            self.assertTrue(verify_gguf(spec).ok)
            bad = ModelSpec("test", str(path), "0" * 64, "Apache-2.0")
            check = verify_gguf(bad)
            self.assertFalse(check.ok)
            self.assertTrue(any("SHA-256" in e for e in check.errors))

    def test_llama_adapter_fail_closed_without_model(self):
        spec = ModelSpec("brak", "/nie/ma/modelu.gguf", "0" * 64, "MIT")
        engine = LlamaCppEngine(spec)
        from gamebuilder.agents.engine import GenerationRequest
        with self.assertRaises(RuntimeError):
            engine.generate(GenerationRequest("director", "s", "u"))


if __name__ == "__main__":
    unittest.main()
