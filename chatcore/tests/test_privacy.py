import copy
import unittest

from chatcore.privacy import (
    AuditLog, InMemoryVault, UserDataStore, backup_projects,
    find_secret_keys, redact_text, restore_backup, sanitize, verify_backup,
)


class VaultTest(unittest.TestCase):
    def test_names_only_and_redacted_repr(self):
        v = InMemoryVault()
        v.put("groq", "wartosc-sekretna")
        self.assertEqual(v.names(), ["groq"])
        self.assertNotIn("wartosc-sekretna", repr(v))
        self.assertEqual(v.get("groq"), "wartosc-sekretna")
        self.assertTrue(v.delete("groq"))
        self.assertIsNone(v.get("groq"))

    def test_empty_rejected(self):
        with self.assertRaises(ValueError):
            InMemoryVault().put("x", "")


class AuditTest(unittest.TestCase):
    def test_hash_chain_and_sanitize(self):
        log = AuditLog(clock=lambda: 1.0)
        log.append("export", {"api_key": "abc", "n": 1})
        log.append("delete", {"categories": ["chats"]})
        self.assertTrue(log.verify())
        self.assertEqual(log.entries[0]["details"]["api_key"], "[redacted]")
        log.entries[0]["details"]["n"] = 2
        self.assertFalse(log.verify())


class UserDataTest(unittest.TestCase):
    def store(self):
        s = UserDataStore(clock=lambda: 2.0)
        s.set("profile", {"name": "Andrzej"})
        s.set("chats", [{"id": 1, "text": "czesc"}])
        return s

    def test_export_import_roundtrip(self):
        payload = self.store().export_data()
        other = UserDataStore()
        other.import_data(payload)
        self.assertEqual(other.data["profile"], {"name": "Andrzej"})

    def test_import_tamper_rejected(self):
        payload = self.store().export_data()
        payload["data"]["profile"]["name"] = "Ktos"
        with self.assertRaises(ValueError):
            UserDataStore().import_data(payload)

    def test_secret_in_data_rejected(self):
        s = UserDataStore()
        with self.assertRaises(ValueError):
            s.set("settings", {"nested": {"access_token": "x"}})
        payload = self.store().export_data()
        payload["data"]["settings"] = {"password": "x"}
        from chatcore.privacy import sha256_of
        payload["sha256"] = sha256_of(payload["data"])
        with self.assertRaises(ValueError):
            UserDataStore().import_data(payload)

    def test_delete_requires_confirm_and_audits(self):
        s = self.store()
        with self.assertRaises(ValueError):
            s.delete_data(["chats"])
        removed = s.delete_data(["chats"], confirm="USUN")
        self.assertTrue(removed["chats"])
        self.assertIsNone(s.data["chats"])
        self.assertEqual(s.audit.entries[-1]["action"], "delete")
        self.assertTrue(s.audit.verify())


class BackupTest(unittest.TestCase):
    def bundle(self):
        return backup_projects(
            [{"id": "g1", "title": "Latarnia"}],
            [{"id": "a1", "title": "Sklep"}],
            clock=lambda: 3.0)

    def test_backup_verify_restore(self):
        b = self.bundle()
        self.assertTrue(verify_backup(b))
        projects = restore_backup(b)
        self.assertEqual(projects["game"][0]["id"], "g1")

    def test_tamper_rejected(self):
        b = copy.deepcopy(self.bundle())
        b["projects"]["app"][0]["title"] = "Inny"
        self.assertFalse(verify_backup(b))
        with self.assertRaises(ValueError):
            restore_backup(b)

    def test_secret_in_project_rejected(self):
        with self.assertRaises(ValueError):
            backup_projects([{"id": "g", "api_key": "x"}], [])


class HelpersTest(unittest.TestCase):
    def test_find_and_redact(self):
        self.assertEqual(find_secret_keys({"a": {"token": 1}}), ["a.token"])
        self.assertEqual(sanitize({"password": "x"})["password"], "[redacted]")
        self.assertEqual(redact_text("klucz abc tu", ["abc"]),
                         "klucz [redacted] tu")


if __name__ == "__main__":
    unittest.main()
