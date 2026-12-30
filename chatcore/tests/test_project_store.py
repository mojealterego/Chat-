"""Logika trwalego magazynu projektow (odpowiednik ProjectStore.kt)."""
import json
import tempfile
import unittest
from pathlib import Path

from chatcore.project_store import ProjectStore, slugify, validate_ir


def ir(title="Latarnia", archetype="narrative"):
    return json.dumps({"ir_version": "1.0", "project": {
        "title": title, "archetype": archetype}, "scenes": []})


class TestProjectStore(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = ProjectStore(Path(self.tmp.name) / "projects")

    def tearDown(self):
        self.tmp.cleanup()

    def test_zapis_lista_wczytanie(self):
        meta = self.store.save("game", ir())
        self.assertEqual(meta.id, "latarnia")
        self.assertEqual([m.id for m in self.store.list("game")],
                         ["latarnia"])
        self.assertEqual(self.store.load("game", "latarnia"), ir())
        self.assertEqual(len(meta.sha256), 64)

    def test_rodzaje_osobno(self):
        self.store.save("game", ir("Gra"))
        self.store.save("app", ir("Aplikacja", "czat"))
        self.assertEqual(len(self.store.list("game")), 1)
        self.assertEqual(len(self.store.list("app")), 1)
        with self.assertRaises(ValueError):
            self.store.list("inne")

    def test_nadpisanie_ten_sam_tytul(self):
        self.store.save("game", ir())
        self.store.save("game", ir(archetype="runner"))
        metas = self.store.list("game")
        self.assertEqual(len(metas), 1)
        self.assertEqual(metas[0].archetype, "runner")

    def test_usuwanie_tylko_z_potwierdzeniem(self):
        self.store.save("app", ir("Sklep", "sklep"))
        with self.assertRaises(ValueError):
            self.store.delete("app", "sklep")
        self.assertEqual(len(self.store.list("app")), 1)
        self.store.delete("app", "sklep", confirmed=True)
        self.assertEqual(self.store.list("app"), [])

    def test_walidacja_ir_fail_closed(self):
        for bad in ("{}", '{"ir_version":"2.0","project":{"title":"X"}}',
                    '{"ir_version":"1.0","project":{}}', "nie json"):
            with self.assertRaises(ValueError):
                validate_ir(bad)

    def test_sekrety_odrzucane(self):
        doc = json.loads(ir())
        doc["project"]["api_key"] = "x"
        with self.assertRaises(ValueError):
            self.store.save("game", json.dumps(doc))

    def test_uszkodzony_plik_pomijany_na_liscie(self):
        self.store.save("game", ir())
        folder = Path(self.tmp.name) / "projects" / "game"
        (folder / "zepsuty.json").write_text("{", encoding="utf-8")
        self.assertEqual([m.id for m in self.store.list("game")],
                         ["latarnia"])
        with self.assertRaises(ValueError):
            self.store.load("game", "zepsuty")

    def test_slug_i_id(self):
        self.assertEqual(slugify("Mgła nad przystanią!"),
                         "mgla-nad-przystania")
        self.assertEqual(slugify("!!!"), "projekt")
        with self.assertRaises(ValueError):
            self.store.load("game", "../sekret")


if __name__ == "__main__":
    unittest.main()
