"""Pamiec dlugoterminowa: zgoda, przeglad/edycja/usuwanie,
wstrzykiwanie do kontekstu z limitem tokenow + audyt UI."""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
from chatcore.i18n import STRINGS, validate_catalog
from chatcore.long_term_memory import (LongTermMemory,
                                       estimate_tokens)

ROOT = pathlib.Path(__file__).resolve().parents[2]
KT = (ROOT / "gamebuilder/android/app/src/main/java/pl/mojealterego"
      "/chatplus/gamebuilder")


def make_memory():
    memory = LongTermMemory()
    memory.add("Uzytkownik fotografuje w Cieszynie", consent=True,
               pinned=True)
    memory.add("Lubi nocne zdjecia latarni", consent=True)
    memory.add("Pracuje nad gra dla par", consent=True)
    return memory


class TestMemoryLogic(unittest.TestCase):
    def test_dodanie_wymaga_zgody(self):
        memory = LongTermMemory()
        with self.assertRaises(PermissionError):
            memory.add("fakt bez zgody")
        self.assertEqual(memory.review()["facts"], [])
        fact = memory.add("fakt za zgoda", consent=True)
        self.assertEqual(len(memory.review()["facts"]), 1)
        self.assertEqual(fact.source, "user")

    def test_propozycja_czeka_na_zatwierdzenie(self):
        memory = make_memory()
        proposal = memory.propose("Model zgaduje: lubi herbate")
        block = memory.context_block("herbate")
        self.assertNotIn("herbate", block["text"])
        memory.approve(proposal.id)
        self.assertIn("herbate",
                      memory.context_block("herbate")["text"])
        other = memory.propose("Odrzucana propozycja")
        self.assertTrue(memory.reject(other.id))
        self.assertEqual(memory.review()["pending"], [])

    def test_sekrety_i_walidacja_odrzucane(self):
        memory = LongTermMemory()
        for bad in ("", "   ", "api_key: abc123", "haslo=xyz",
                    "x" * 501):
            with self.assertRaises(ValueError):
                memory.add(bad, consent=True)

    def test_edycja_przypiecie_usuwanie(self):
        memory = make_memory()
        fact = memory.review()["facts"][-1]
        memory.edit(fact["id"], "Pracuje nad aplikacja Chat+")
        memory.set_pinned(fact["id"], True)
        texts = [f["text"] for f in memory.review()["facts"]]
        self.assertIn("Pracuje nad aplikacja Chat+", texts)
        with self.assertRaises(PermissionError):
            memory.delete(fact["id"])
        self.assertTrue(memory.delete(fact["id"], confirm="USUN"))
        self.assertFalse(memory.delete(fact["id"], confirm="USUN"))
        with self.assertRaises(KeyError):
            memory.edit("brak", "x")

    def test_kontekst_limit_tokenow_i_trafnosc(self):
        memory = LongTermMemory()
        memory.add("Przypiety fakt o fotografii", consent=True,
                   pinned=True)
        for i in range(30):
            memory.add(f"Fakt numer {i} o temacie {i} " + "x" * 80,
                       consent=True)
        block = memory.context_block("fotografii", token_budget=64)
        self.assertLessEqual(block["tokens"], 64)
        self.assertIn("Przypiety", block["text"])
        self.assertTrue(block["omitted"])
        self.assertEqual(
            memory.context_block(token_budget=0)["text"], "")
        self.assertEqual(estimate_tokens(""), 0)

    def test_eksport_import_i_hash(self):
        memory = make_memory()
        restored = LongTermMemory.import_(memory.export())
        self.assertEqual(restored.state_hash(), memory.state_hash())
        with self.assertRaises(ValueError):
            LongTermMemory.import_({"version": 2, "facts": []})
        with self.assertRaises(PermissionError):
            memory.clear()
        self.assertEqual(memory.clear(confirm="USUN"), 3)


class TestMemoryUi(unittest.TestCase):
    def test_klucze_i18n_spojne(self):
        self.assertEqual(validate_catalog(), [])
        for lang in ("pl", "en"):
            self.assertIn("modul.pamiec", STRINGS[lang])
            self.assertIn("karta.pamiec.tytul", STRINGS[lang])
            self.assertIn("karta.pamiec.kontekst", STRINGS[lang])

    def test_ekran_pamiec_w_nawigacji_i_strings(self):
        main = (KT / "MainActivity.kt").read_text()
        card = (KT / "MemoryCard.kt").read_text()
        strings = (KT / "Strings.kt").read_text()
        self.assertIn('PAMIEC("modul.pamiec")', main)
        self.assertIn("MemoryCard(language, store)", main)
        self.assertIn("MEMORY_TOKEN_BUDGET", card)
        self.assertIn('deleteFact(fact.id, "USUN")', card)
        self.assertIn('"karta.pamiec.tytul"', strings)
        self.assertIn('"modul.pamiec"', strings)
        self.assertNotIn("Button(", card.replace("A11yButton(", "")
                         .replace("A11yOutlinedButton(", ""))

    def test_magazyn_pamieci_zgoda_fail_closed(self):
        store = (KT / "PersistentStore.kt").read_text()
        self.assertIn("interface MemoryStore", store)
        self.assertIn("if (!consent", store)
        self.assertIn('confirm != "USUN"', store)
        self.assertIn("memory_facts", store)
        self.assertIn("memory_pending", store)


if __name__ == "__main__":
    unittest.main()
