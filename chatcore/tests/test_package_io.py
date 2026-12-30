"""Import/eksport .oxg/.oxa: logika + audyt statyczny SAF Androida."""
import hashlib
import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from chatcore.package_io import (export_package, import_package,
                                 verify_package)
from chatcore.project_store import ProjectStore

ROOT = Path(__file__).resolve().parents[2]
PKG = (ROOT / "gamebuilder/android/app/src/main/java/pl/mojealterego"
       "/chatplus/gamebuilder")


def ir(title="Latarnia"):
    return json.dumps({"ir_version": "1.0", "project": {
        "title": title, "archetype": "narrative"}, "scenes": []})


def rebuild(files):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for name, data in files.items():
            zf.writestr(name, data)
    return buf.getvalue()


class TestPackageIo(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = ProjectStore(Path(self.tmp.name) / "projects")

    def tearDown(self):
        self.tmp.cleanup()

    def test_roundtrip_game_i_app(self):
        for kind in ("game", "app"):
            data = export_package(kind, ir())
            self.assertEqual(verify_package(kind, data), [])
            meta = import_package(kind, data, self.store)
            self.assertEqual(meta.title, "Latarnia")
            self.assertEqual(self.store.load(kind, meta.id), ir())

    def test_eksport_deterministyczny(self):
        self.assertEqual(export_package("game", ir()),
                         export_package("game", ir()))

    def test_hash_niezgodny_odrzucony_przed_zapisem(self):
        with zipfile.ZipFile(io.BytesIO(export_package("game", ir()))) as zf:
            files = {n: zf.read(n) for n in zf.namelist()}
        files["game.json"] = ir("Podmieniona").encode()
        with self.assertRaises(ValueError):
            import_package("game", rebuild(files), self.store)
        self.assertEqual(self.store.list("game"), [])

    def test_plik_spoza_manifestu_i_traversal(self):
        with zipfile.ZipFile(io.BytesIO(export_package("app", ir()))) as zf:
            files = {n: zf.read(n) for n in zf.namelist()}
        files["extra.txt"] = b"x"
        self.assertTrue(verify_package("app", rebuild(files)))
        files["../evil.json"] = b"{}"
        errors = verify_package("app", rebuild(files))
        self.assertTrue(any("sciezka" in e for e in errors))

    def test_zly_rodzaj_i_brak_manifestu(self):
        data = export_package("game", ir())
        self.assertTrue(verify_package("app", data))
        self.assertTrue(verify_package("game", b"nie zip"))
        self.assertTrue(verify_package(
            "game", rebuild({"game.json": ir().encode()})))

    def test_pelna_paczka_z_dodatkowymi_plikami_w_manifestcie(self):
        # Paczka wydania: wiecej plikow, wszystkie w manifestcie.
        files = {"game.json": ir().encode(),
                 "gdd.json": b"{}", "release-gate.json": b'{"ok": true}'}
        manifest = {"oxg_version": "1.0", "format": "oxg-cartridge",
                    "files": {n: hashlib.sha256(d).hexdigest()
                              for n, d in files.items()}}
        files["oxg-manifest.json"] = json.dumps(manifest).encode()
        meta = import_package("game", rebuild(files), self.store)
        self.assertEqual(meta.title, "Latarnia")


class TestPackageIoAndroid(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.kt = (PKG / "PackageIo.kt").read_text(encoding="utf-8")
        cls.card = (PKG / "ProjectsCard.kt").read_text(encoding="utf-8")
        cls.strings = (PKG / "Strings.kt").read_text(encoding="utf-8")

    def test_saf_bez_uprawnien(self):
        self.assertIn("CreateDocument(PackageIo.MIME)", self.card)
        self.assertIn("OpenDocument()", self.card)
        self.assertIn("contentResolver.openOutputStream", self.card)
        self.assertIn("contentResolver", self.card)
        self.assertNotIn("READ_EXTERNAL_STORAGE", self.card + self.kt)
        self.assertNotIn("WRITE_EXTERNAL_STORAGE", self.card + self.kt)

    def test_weryfikacja_przed_zapisem(self):
        self.assertIn("PackageIo.importPackage(kind, bytes)", self.card)
        self.assertLess(self.card.index("importPackage"),
                        self.card.index("store.save(kind, raw)"))
        for token in ("SHA-256", "hash niezgodny", "plik spoza manifestu",
                      "brak manifestu", "MAX_PACKAGE_BYTES",
                      "MAX_ENTRIES", "validateIr"):
            self.assertIn(token, self.kt)

    def test_rozszerzenia_i_teksty(self):
        self.assertIn('".oxg"', self.kt)
        self.assertIn('".oxa"', self.kt)
        for key in ("eksportuj", "importuj", "wyeksportowano",
                    "zaimportowano"):
            self.assertEqual(
                self.strings.count(f"karta.projekty.{key}"), 2, key)


if __name__ == "__main__":
    unittest.main()
