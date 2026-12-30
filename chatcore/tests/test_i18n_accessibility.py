"""Dostepnosc i jezyki: katalog PL/EN, ustawienia, audyt a11y."""
import unittest
from pathlib import Path

from chatcore.accessibility import (
    MIN_CONTRAST_TEXT, MIN_TOUCH_TARGET_DP, TOKENS, audit_kotlin_source,
    audit_tokens, contrast_ratio,
)
from chatcore.i18n import STRINGS, module_keys, t, validate_catalog
from chatcore.settings import AppSettings

ROOT = Path(__file__).resolve().parents[2]
KT_DIR = (ROOT / "gamebuilder/android/app/src/main/java/pl/"
          "mojealterego/chatplus/gamebuilder")


class CatalogTest(unittest.TestCase):
    def test_catalog_consistent(self):
        self.assertEqual(validate_catalog(), [])

    def test_module_labels_both_languages(self):
        keys = module_keys()
        self.assertEqual(len(keys), 15)  # 14 modulow + Ustawienia
        for key in keys:
            self.assertTrue(t(key, "pl"))
            self.assertTrue(t(key, "en"))

    def test_placeholders_render(self):
        self.assertEqual(
            t("ustawienia.rozmiar_tekstu", "pl", procent=120),
            "Rozmiar tekstu: 120%")
        self.assertEqual(
            t("a11y.modul_wybrany", "en", nazwa="Chat"),
            "Module Chat, selected")

    def test_unknown_language_and_key_fail(self):
        with self.assertRaises(ValueError):
            t("modul.czat", "de")
        with self.assertRaises(KeyError):
            t("modul.nie_ma", "en")


class SettingsTest(unittest.TestCase):
    def test_defaults_and_roundtrip(self):
        s = AppSettings()
        self.assertEqual((s.language, s.text_scale, s.theme),
                         ("pl", 1.0, "system"))
        self.assertEqual(AppSettings.from_dict(s.to_dict()), s)
        self.assertEqual(AppSettings.from_dict({}), s)

    def test_effective_dark(self):
        self.assertTrue(AppSettings(theme="dark").effective_dark(False))
        self.assertFalse(AppSettings(theme="light").effective_dark(True))
        self.assertTrue(AppSettings(theme="system").effective_dark(True))
        self.assertFalse(AppSettings(theme="system").effective_dark(False))

    def test_text_scale_steps_clamped(self):
        s = AppSettings(text_scale=1.48).with_text_scale_step(5)
        self.assertEqual(s.text_scale, 1.50)
        s = AppSettings(text_scale=0.87).with_text_scale_step(-5)
        self.assertEqual(s.text_scale, 0.85)

    def test_invalid_rejected(self):
        for bad in ({"language": "de"}, {"theme": "auto"},
                    {"text_scale": 2.0}, {"text_scale": 0.5},
                    {"nieznane": 1}):
            with self.assertRaises(ValueError):
                AppSettings.from_dict(bad)


class AccessibilityTest(unittest.TestCase):
    def test_contrast_known_values(self):
        self.assertAlmostEqual(contrast_ratio("#000000", "#FFFFFF"),
                               21.0, places=1)
        self.assertAlmostEqual(contrast_ratio("#FFFFFF", "#FFFFFF"),
                               1.0, places=2)

    def test_tokens_wcag_aa(self):
        self.assertEqual(audit_tokens(), [])
        for theme in ("light", "dark"):
            ratio = contrast_ratio(TOKENS[theme]["on_background"],
                                   TOKENS[theme]["background"])
            self.assertGreaterEqual(ratio, MIN_CONTRAST_TEXT)

    def test_touch_target_48dp(self):
        self.assertEqual(MIN_TOUCH_TARGET_DP, 48)

    def test_android_screens_pass_audit(self):
        source = "\n".join(p.read_text("utf-8") for p in sorted(KT_DIR.glob("*.kt")))
        self.assertEqual(audit_kotlin_source(source), [])
        self.assertIn("UstawieniaCard", source)
        self.assertIn("scaledTypography", source)

    def test_audit_catches_regressions(self):
        bad = "Button(onClick = {}) { Text(\"x\") }\n" * 3
        problems = audit_kotlin_source(bad)
        self.assertTrue(any("48" in p for p in problems))
        self.assertTrue(any("contentDescription" in p for p in problems))
        self.assertTrue(any("heading" in p for p in problems))


if __name__ == "__main__":
    unittest.main()
