"""Undo/redo UI Builderow + ekran BYOK: audyt statyczny i logika."""
import os, sys, unittest
ROOT = os.path.join(os.path.dirname(__file__), "..", "..")
KT = os.path.join(ROOT, "gamebuilder/android/app/src/main/java/"
                  "pl/mojealterego/chatplus/gamebuilder")
def read(*p): return open(os.path.join(*p), encoding="utf-8").read()
class UndoByokUiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.journal = read(KT, "JournalCloudCards.kt")
        cls.game = read(KT, "GameBuilderCards.kt")
        cls.app = read(KT, "AppChatCards.kt")
        cls.main = read(KT, "MainActivity.kt")
        cls.strings = read(KT, "Strings.kt")
        sys.path.insert(0, os.path.join(ROOT, "chatcore"))
        # transactions/cloud_adapter sa na main (poprzedni commit);
        # w stagingu bierzemy je z poprzedniego push-dira, jesli brak.
        try:
            import transactions, cloud_adapter
        except ImportError:
            sys.path.insert(0, os.path.expanduser(
                "~/workspace/projects/chat-pdf-wdrozenie-push/chatcore"))
            import transactions, cloud_adapter
        cls.tx, cls.cloud = transactions, cloud_adapter
        import i18n; cls.i18n = i18n
    def test_journal_undo_redo_logic(self):
        j = self.tx.ProjectJournal({"project": {"title": "a"}}, "game")
        j.apply("load", {"project": {"title": "b"}})
        self.assertEqual(j.undo()["project"]["title"], "a")
        self.assertEqual(j.redo()["project"]["title"], "b")
        self.assertTrue(j.verify())
    def test_journal_kotlin_mirror(self):
        for token in ("class ProjectJournalState", "fun undo()",
                      "fun redo()", "canUndo", "canRedo",
                      "MessageDigest", "redoStack.clear()"):
            self.assertIn(token, self.journal)
    def test_game_builder_wired(self):
        self.assertIn("ProjectJournalState(project.rawJson)", self.game)
        self.assertIn('journal.apply("load", loaded)', self.game)
        self.assertIn("UndoRedoBar(language, journal", self.game)
    def test_app_builder_wired(self):
        self.assertIn('journal.apply("archetype"', self.app)
        self.assertIn('journal.apply("load", loaded)', self.app)
        self.assertIn("UndoRedoBar(language, journal", self.app)
    def test_byok_screen_gates(self):
        for token in ("CloudByokCard", "confirmOverUsd", "budgetUsd",
                      "zablokowane_off", "zablokowane_koszt",
                      "zablokowane_budzet", "zablokowane_klucz",
                      "keyInKeystore = false"):
            self.assertIn(token, self.journal)
        self.assertIn('CHMURA("modul.chmura")', self.main)
        self.assertIn("CloudByokCard(language)", self.main)
    def test_cloud_logic_gates(self):
        a = self.cloud.CloudAdapter(enabled=False)
        with self.assertRaises(self.cloud.CloudBlocked):
            a.complete("x", estimated_cost_usd=0.25)
        a = self.cloud.CloudAdapter(
            transport=self.cloud.mock_transport,
            key_resolver=lambda: "k", enabled=True)
        with self.assertRaises(self.cloud.CloudBlocked):
            a.complete("x", estimated_cost_usd=0.25, confirmed=False)
        out = a.complete("x", estimated_cost_usd=0.25, confirmed=True)
        self.assertIn("mock-byok", out["text"])
    def test_i18n_keys_pl_en_and_strings(self):
        keys = [k for k in self.i18n.STRINGS["pl"]
                if k.startswith(("karta.undo.", "karta.chmura."))
                or k == "modul.chmura"]
        self.assertGreaterEqual(len(keys), 20)
        for k in keys:
            self.assertIn(k, self.i18n.STRINGS["en"])
            self.assertEqual(self.strings.count('"%s"' % k), 2, k)
    def test_no_hardcoded_gate_bypass(self):
        self.assertNotIn("enabled = true", self.journal.split(
            "CloudByokCard")[1].split("val confirmOverUsd")[0]
            .replace("mutableStateOf(false)", ""))
        self.assertIn("mutableStateOf(false)", self.journal)
if __name__ == "__main__":
    unittest.main()
