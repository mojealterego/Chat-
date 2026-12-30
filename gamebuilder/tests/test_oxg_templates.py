import copy
import hashlib
import json
import pathlib
import sys
import tempfile
import unittest
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import oxg
import templates

EXAMPLE = (pathlib.Path(__file__).resolve().parents[1]
           / "examples" / "mala-gra-2d.json")
MANIFESTS = (pathlib.Path(__file__).resolve().parents[1]
             / "examples" / "szablony")


def load():
    return json.loads(EXAMPLE.read_text(encoding="utf-8"))


class OxgPackTest(unittest.TestCase):
    def test_pack_verify_unpack_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "latarnia.oxg"
            manifest = oxg.pack_oxg(load(), out)
            self.assertTrue(manifest["release_gate_ok"])
            self.assertEqual(oxg.verify_oxg(out), [])
            unpacked = pathlib.Path(tmp) / "rozpakowana"
            oxg.unpack_oxg(out, unpacked)
            for rel in oxg.REQUIRED_ENTRIES:
                self.assertTrue((unpacked / rel).is_file(), rel)
            doc = json.loads((unpacked / "game.json").read_text())
            self.assertEqual(doc["project"]["id"], "latarnia")
            self.assertIn("AI", (unpacked / "AI-DISCLOSURE.txt")
                          .read_text(encoding="utf-8"))

    def test_pack_is_deterministic(self):
        with tempfile.TemporaryDirectory() as tmp:
            a, b = pathlib.Path(tmp) / "a.oxg", pathlib.Path(tmp) / "b.oxg"
            oxg.pack_oxg(load(), a)
            oxg.pack_oxg(load(), b)
            self.assertEqual(hashlib.sha256(a.read_bytes()).hexdigest(),
                             hashlib.sha256(b.read_bytes()).hexdigest())

    def test_tampered_package_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "gra.oxg"
            oxg.pack_oxg(load(), out)
            bad = pathlib.Path(tmp) / "bad.oxg"
            with zipfile.ZipFile(out) as zin, \
                    zipfile.ZipFile(bad, "w") as zout:
                for name in zin.namelist():
                    data = zin.read(name)
                    if name == "game.json":
                        data = data.replace(b"Latarnia", b"Podmieniona")
                    zout.writestr(name, data)
            errors = oxg.verify_oxg(bad)
            self.assertTrue(any("hash" in e for e in errors), errors)
            with self.assertRaises(oxg.OxgError):
                oxg.unpack_oxg(bad, pathlib.Path(tmp) / "x")

    def test_path_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            evil = pathlib.Path(tmp) / "evil.oxg"
            with zipfile.ZipFile(evil, "w") as zf:
                zf.writestr("../ucieczka.txt", "x")
            errors = oxg.verify_oxg(evil)
            self.assertTrue(any("ścieżka" in e for e in errors), errors)


class ReleaseGateTest(unittest.TestCase):
    def test_example_passes_with_playtest(self):
        gate = oxg.release_gate(load())
        self.assertTrue(gate["ok"], gate["errors"])
        self.assertTrue(gate["checks"]["playtest"]["ok"])
        self.assertTrue(gate["checks"]["playtest"]["steps"])

    def test_ai_without_disclosure_blocks_pack(self):
        doc = load()
        doc["assets"][0]["origin"] = "generated_ai"
        doc["provenance"]["ai_assets"] = [{
            "asset_id": doc["assets"][0]["id"], "tool": "model-x",
            "license": "own"}]
        gate = oxg.release_gate(doc, disclosure_shown=False)
        self.assertFalse(gate["ok"])
        with tempfile.TemporaryDirectory() as tmp:
            out = pathlib.Path(tmp) / "gra.oxg"
            with self.assertRaises(oxg.OxgError):
                oxg.pack_oxg(doc, out, disclosure_shown=False)
            self.assertFalse(out.exists())  # fail-closed, brak pliku

    def test_copyleft_license_blocks(self):
        doc = load()
        doc["assets"][0]["license"] = "GPL-3.0"
        gate = oxg.release_gate(doc)
        self.assertFalse(gate["ok"])
        self.assertTrue(any("licencja" in e for e in gate["errors"]))

    def test_strict_placeholders_blocks(self):
        self.assertTrue(oxg.release_gate(load())["ok"])
        gate = oxg.release_gate(load(), strict_placeholders=True)
        self.assertFalse(gate["ok"])

    def test_unreachable_ending_fails_playtest(self):
        doc = load()
        for scene in doc["scenes"]:
            scene.pop("choices", None)
            scene.pop("next", None)
        gate = oxg.release_gate(doc)
        self.assertFalse(gate["ok"])


class TemplatesTest(unittest.TestCase):
    def test_five_templates_pass_gate_and_pack(self):
        self.assertEqual(len(templates.TEMPLATES), 5)
        with tempfile.TemporaryDirectory() as tmp:
            for tpl in templates.TEMPLATES:
                doc, gdd = templates.build_template(tpl["id"])
                gate = oxg.release_gate(doc, gdd)
                self.assertTrue(gate["ok"], (tpl["id"], gate["errors"]))
                out = pathlib.Path(tmp) / f"{tpl['id']}.oxg"
                oxg.pack_oxg(doc, out, gdd)
                self.assertEqual(oxg.verify_oxg(out), [], tpl["id"])

    def test_template_manifests_in_repo_are_current(self):
        for tpl in templates.TEMPLATES:
            path = MANIFESTS / f"{tpl['id']}.oxg-manifest.json"
            saved = json.loads(path.read_text(encoding="utf-8"))
            self.assertEqual(saved, templates.template_manifest(tpl["id"]))


if __name__ == "__main__":
    unittest.main()
