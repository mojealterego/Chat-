"""Audyt statyczny trwalego DataStore ustawien i sesji czatu.

Bez buildu APK: kontrakt + implementacja Preferences DataStore,
walidacja ustawien zgodna z chatcore/settings.py, kodek historii
z ucieczka separatorow, limit wiadomosci, podpiecie w UI,
zaleznosc w build.gradle, brak sekretow w magazynie.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KT = (ROOT / "gamebuilder/android/app/src/main/java/pl/"
      "mojealterego/chatplus/gamebuilder")


def read(name):
    return (KT / name).read_text("utf-8")


class TestDataStoreAndroid(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.store = read("PersistentStore.kt")
        cls.main = read("MainActivity.kt")
        cls.chat = read("AppChatCards.kt")
        cls.gradle = (ROOT / "gamebuilder/android/app/"
                      "build.gradle.kts").read_text("utf-8")

    def test_kontrakt_i_implementacja(self):
        for sym in ("interface SettingsStore", "interface ChatSessionStore",
                    "class DataStorePersistentStore",
                    "preferencesDataStore", "Flow<AppSettings>",
                    "Flow<List<ChatMessage>>", "suspend fun update",
                    "suspend fun append", "suspend fun clear"):
            self.assertIn(sym, self.store)

    def test_walidacja_ustawien_jak_settings_py(self):
        self.assertIn('language == "en"', self.store)
        self.assertIn("coerceIn(0.85f, 1.50f)", self.store)
        self.assertIn('setOf("light", "dark")', self.store)
        self.assertIn('"system"', self.store)

    def test_klucze_i_jeden_magazyn(self):
        for key in ('"language"', '"text_scale"', '"theme_mode"',
                    '"chat_history"', '"chatplus"'):
            self.assertIn(key, self.store)
        self.assertEqual(self.store.count("preferencesDataStore("), 1)

    def test_kodek_historii_i_limit(self):
        self.assertIn("encodeHistory", self.store)
        self.assertIn("decodeHistory", self.store)
        self.assertIn("MAX_MESSAGES = 200", self.store)
        self.assertIn("takeLast(MAX_MESSAGES)", self.store)
        self.assertIn('role == "user" || role == "assistant"',
                      self.store)

    def test_blad_odczytu_fail_closed(self):
        self.assertIn("catch { error ->", self.store)
        self.assertIn("error is IOException", self.store)
        self.assertIn("emptyPreferences()", self.store)

    def test_brak_sekretow_w_magazynie(self):
        # Jedyny dozwolony wystep tych slow: obronny SECRET_PATTERN
        # odrzucajacy sekrety w tytulach/tresci (fail-closed).
        # Poza nim magazyn nie moze miec pol/kluczy sekretow.
        self.assertIn("SECRET_PATTERN", self.store)
        cleaned = re.sub(r"private val SECRET_PATTERN = Regex\(.*?IGNORE_CASE\)",
                         "", self.store, flags=re.S)
        cleaned = cleaned.replace("SECRET_PATTERN", "")
        lowered = cleaned.lower()
        for word in ("password", "token", "secret", "api_key"):
            self.assertNotIn(word, lowered)

    def test_podpiecie_ui(self):
        self.assertIn("DataStorePersistentStore(context)", self.main)
        self.assertIn("store.settings.collectAsState", self.main)
        self.assertIn("store.history.collectAsState", self.main)
        self.assertIn("store.update", self.main)
        self.assertIn("store.append(messages)", self.main)
        self.assertIn("history: List<ChatMessage>", self.chat)
        # Para user/assistant z wspolnego chatExchange (modul Czat
        # i petla glosowa modulu Glos) dopisywana przez onAppend.
        self.assertIn("chatExchange(history, input)", self.chat)
        self.assertIn("onAppend(messages)", self.chat)
        self.assertNotIn("var history by remember", self.chat)
        self.assertNotIn('var language by remember', self.main)

    def test_zaleznosc_datastore(self):
        self.assertIn(
            "androidx.datastore:datastore-preferences:1.1.1",
            self.gradle)

    def test_importy_uzyte(self):
        imports = re.findall(r"^import\s+([\w.]+)$", self.store, re.M)
        body = re.sub(r"^import\s+[\w.]+$", "", self.store, flags=re.M)
        for imp in imports:
            sym = imp.split(".")[-1]
            self.assertRegex(body, r"\b" + re.escape(sym) + r"\b", imp)


if __name__ == "__main__":
    unittest.main()
