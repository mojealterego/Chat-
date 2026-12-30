import copy
import io
import json
import pathlib
import sys
import unittest
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from validator import validate  # noqa: E402
from wizard import ARCHETYPES, generate  # noqa: E402
from export_kotlin import export  # noqa: E402
import package as oxa  # noqa: E402

EXAMPLES = pathlib.Path(__file__).resolve().parents[1] / "examples"


class WizardTests(unittest.TestCase):
    def test_all_archetypes_valid(self):
        for arch in ARCHETYPES:
            rep = validate(generate(arch, "Test"))
            self.assertEqual(rep.errors, [], f"{arch}: {rep.errors}")

    def test_examples_on_disk_valid_and_current(self):
        for arch in ARCHETYPES:
            doc = json.loads((EXAMPLES / f"kreator-{arch}.json")
                             .read_text(encoding="utf-8"))
            self.assertEqual(validate(doc).errors, [], arch)
            self.assertEqual(doc, generate(arch, doc["app"]["title"]))


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.doc = generate("lista-detail", "Test")

    def test_unreachable_screen(self):
        doc = copy.deepcopy(self.doc)
        doc["screens"].append({"id": "sierota", "kind": "custom",
                               "title": "Sierota", "components": [],
                               "actions": []})
        self.assertTrue(any("nieosiagalny" in e
                            for e in validate(doc).errors))

    def test_dead_action(self):
        doc = copy.deepcopy(self.doc)
        doc["screens"][0]["actions"].append(
            {"id": "pusta", "kind": "custom", "label": "Nic"})
        self.assertTrue(any("martwa akcja" in e
                            for e in validate(doc).errors))

    def test_navigate_to_missing_screen(self):
        doc = copy.deepcopy(self.doc)
        doc["screens"][0]["actions"][0]["target"] = "nie-ma"
        self.assertTrue(any("nie istnieje" in e
                            for e in validate(doc).errors))

    def test_unjustified_permission(self):
        doc = copy.deepcopy(self.doc)
        doc["permissions"] = [{"name": "location",
                               "rationale": "bo tak"}]
        self.assertTrue(any("nieuzasadnione" in e
                            for e in validate(doc).errors))

    def test_dangerous_permission_needs_rationale(self):
        doc = generate("galeria-foto", "Test")
        doc["permissions"][0].pop("rationale")
        self.assertTrue(any("rationale" in e
                            for e in validate(doc).errors))

    def test_ai_without_disclosure(self):
        doc = generate("czat", "Test")
        doc["ai_policy"] = {}
        errs = validate(doc).errors
        self.assertTrue(any("oznaczenia" in e for e in errs))
        self.assertTrue(any("zgłaszania" in e or "zglaszania" in e
                            for e in errs))

    def test_form_required_field_without_validation(self):
        doc = generate("formularz", "Test")
        doc["screens"][0]["components"][0]["form_fields"][0].pop("validation")
        self.assertTrue(any("bez walidacji" in e
                            for e in validate(doc).errors))

    def test_ai_asset_without_provenance(self):
        doc = copy.deepcopy(self.doc)
        doc["assets"] = [{"id": "logo", "origin": "generated_ai"}]
        self.assertTrue(any("provenance" in e
                            for e in validate(doc).errors))


class ExportTests(unittest.TestCase):
    def test_export_all_archetypes(self):
        for arch in ARCHETYPES:
            files = export(generate(arch, "Test"))
            self.assertIn("MainActivity.kt", files)
            self.assertIn("Models.kt", files)
            self.assertIn("AndroidManifest.xml", files)
            self.assertIn("fun App()", files["MainActivity.kt"])

    def test_manifest_only_declared_permissions(self):
        files = export(generate("lista-detail", "Test"))
        self.assertNotIn("uses-permission", files["AndroidManifest.xml"])
        files = export(generate("galeria-foto", "Test"))
        self.assertIn("android.permission.CAMERA",
                      files["AndroidManifest.xml"])

    def test_export_rejects_invalid(self):
        doc = generate("czat", "Test")
        doc["screens"] = []
        with self.assertRaises(ValueError):
            export(doc)


class PackageTests(unittest.TestCase):
    def test_pack_verify_roundtrip_all_archetypes(self):
        for arch in ARCHETYPES:
            data = oxa.pack(generate(arch, "Test"))
            self.assertEqual(oxa.verify(data), [], arch)

    def test_pack_deterministic(self):
        doc = generate("sklep", "Test")
        self.assertEqual(oxa.pack(doc), oxa.pack(doc))

    def test_tampered_file_rejected(self):
        data = oxa.pack(generate("czat", "Test"))
        buf = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(data)) as zin, \
                zipfile.ZipFile(buf, "w") as zout:
            for name in zin.namelist():
                content = zin.read(name)
                if name == "app.json":
                    content = content.replace(b"Test", b"Hack")
                zout.writestr(name, content)
        self.assertTrue(oxa.verify(buf.getvalue()))

    def test_gate_blocks_copyleft_asset(self):
        doc = generate("lista-detail", "Test")
        doc["assets"] = [{"id": "ikona", "origin": "licensed",
                          "license": "GPL-3.0"}]
        with self.assertRaises(ValueError):
            oxa.pack(doc)


if __name__ == "__main__":
    unittest.main()
