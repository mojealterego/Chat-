import json
import tempfile
import unittest
from pathlib import Path

from tools.omega_toolchain import (
    ToolchainError,
    load_lock,
    plan,
    safe_member,
    validate_record,
)


class OmegaToolchainTests(unittest.TestCase):
    def test_lock_contains_pinned_gradle_java_and_api37(self):
        lock = load_lock(Path(__file__).resolve().parents[1])
        self.assertEqual(lock["gradle"]["version"], "9.6.0")
        self.assertEqual(lock["java"]["version"], "21.0.13+2")
        ids = {x["id"] for x in lock["android_sdk"]["packages"]}
        self.assertEqual(ids, {"cmdline-tools;17.0", "platforms;android-37.0", "build-tools;37.0.0"})

    def test_validate_rejects_non_https_or_bad_digest(self):
        with self.assertRaises(ToolchainError):
            validate_record({"url": "http://example.invalid/a", "sha256": "0" * 64, "size": 1})
        with self.assertRaises(ToolchainError):
            validate_record({"url": "https://example.invalid/a", "sha256": "x", "size": 1})

    def test_archive_path_traversal_is_rejected(self):
        with self.assertRaises(ToolchainError):
            safe_member("../escape")
        with self.assertRaises(ToolchainError):
            safe_member("/absolute")

    def test_plan_is_deterministic_without_download(self):
        root = Path(__file__).resolve().parents[1]
        first = plan(root)
        second = plan(root)
        self.assertEqual(first, second)
        self.assertEqual(first["android_api"], 37)
        self.assertEqual(len(first["entries"]), 5)


if __name__ == "__main__":
    unittest.main()
