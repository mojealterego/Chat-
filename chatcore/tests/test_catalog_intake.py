#!/usr/bin/env python3
"""Testy pol intake wag w katalogu modeli (docs/INTAKE-WAG.md)."""
import copy
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from catalog import (INTAKE_STATUSES, MODELS, get_model,  # noqa: E402
                     intake_candidates, validate_catalog)


class CatalogIntakeTest(unittest.TestCase):
    def test_catalog_with_intake_valid(self):
        self.assertEqual(validate_catalog(), [])

    def test_every_model_has_intake_fields(self):
        for m in MODELS:
            intake = m["intake"]
            self.assertIn(intake["status"], INTAKE_STATUSES)
            self.assertEqual(intake["procedure"], "docs/INTAKE-WAG.md")
            # Hashow/URL/rozmiarow nie wymyslamy: przed pobraniem None.
            self.assertIsNone(intake["source_repo"])
            self.assertIsNone(intake["file_name"])
            self.assertIsNone(intake["size_bytes"])
            self.assertIsNone(m["sha256"])
            self.assertFalse(m["verified"])

    def test_granite_first_candidates(self):
        ids = [m["id"] for m in intake_candidates()]
        self.assertEqual(ids, ["granite-4.0-micro", "granite-4.0-tiny"])
        for model_id in ids:
            m = get_model(model_id)
            self.assertFalse(m["conditional"])
            self.assertTrue(m["intake"]["license_verified"])
            self.assertIn("ibm-granite", m["intake"]["source_org"])
            self.assertIn("Apache-2.0", m["license"])
            self.assertGreater(m["intake"]["size_estimate_gb"], 0)
            self.assertGreater(m["intake"]["ram_estimate_gb"],
                               m["intake"]["size_estimate_gb"])

    def test_conditional_models_not_candidates(self):
        ids = [m["id"] for m in intake_candidates()]
        for m in MODELS:
            if m["conditional"]:
                self.assertNotIn(m["id"], ids)
                self.assertFalse(m["intake"]["license_verified"])

    def test_ready_status_requires_source_file_size_hash(self):
        m = copy.deepcopy(get_model("granite-4.0-micro"))
        m["intake"]["status"] = "gotowy-do-pobrania"
        errors = validate_catalog([m])
        self.assertTrue(any("source_repo" in e for e in errors))
        self.assertTrue(any("SHA-256" in e for e in errors))
        m["intake"].update(source_repo="ibm-granite/przyklad",
                           file_name="model-Q4_K_M.gguf",
                           size_bytes=123)
        m["sha256"] = "a" * 64
        self.assertEqual(validate_catalog([m]), [])

    def test_verified_requires_intake_verified_status(self):
        m = copy.deepcopy(get_model("granite-4.0-micro"))
        m["sha256"] = "b" * 64
        m["verified"] = True
        self.assertTrue(validate_catalog([m]))
        m["intake"].update(status="zweryfikowany",
                           source_repo="ibm-granite/przyklad",
                           file_name="model-Q4_K_M.gguf",
                           size_bytes=123)
        self.assertEqual(validate_catalog([m]), [])

    def test_conditional_cannot_pass_intake(self):
        m = copy.deepcopy(get_model("falcon-h1-0.5b"))
        m["intake"]["status"] = "gotowy-do-pobrania"
        self.assertTrue(validate_catalog([m]))

    def test_bad_estimates_rejected(self):
        m = copy.deepcopy(get_model("granite-4.0-micro"))
        m["intake"]["ram_estimate_gb"] = 0
        self.assertTrue(validate_catalog([m]))
        m = copy.deepcopy(get_model("granite-4.0-micro"))
        m["intake"]["status"] = "nieznany"
        self.assertTrue(validate_catalog([m]))


if __name__ == "__main__":
    unittest.main()
