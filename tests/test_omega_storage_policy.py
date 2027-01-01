import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.omega_storage_policy import StoragePolicyError, audit, is_lfs_pointer, load_policy


class OmegaStoragePolicyTests(unittest.TestCase):
    def test_repository_policy_is_valid_and_audit_passes(self):
        root = Path(__file__).resolve().parents[1]
        policy = load_policy(root)
        self.assertEqual(policy["format"], "omega-storage-policy-v1")
        report = audit(root)
        self.assertEqual(report["status"], "PASS")
        self.assertGreater(report["tracked_files"], 100)

    def test_lfs_pointer_is_strict(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "model.gguf"
            path.write_text("version https://git-lfs.github.com/spec/v1\noid sha256:" + "a" * 64 + "\nsize 123\n", encoding="utf-8")
            self.assertTrue(is_lfs_pointer(path, 4096))
            path.write_text("version https://git-lfs.github.com/spec/v1\noid sha256:bad\nsize 123\n", encoding="utf-8")
            self.assertFalse(is_lfs_pointer(path, 4096))

    def test_policy_rejects_unknown_retention_class(self):
        root = Path(__file__).resolve().parents[1]
        original = (root / "supply-chain/storage-policy.json").read_text(encoding="utf-8")
        policy = json.loads(original)
        policy["retention"]["source"]["class"] = "unknown"
        with tempfile.TemporaryDirectory() as directory:
            temp_root = Path(directory)
            (temp_root / "supply-chain").mkdir()
            (temp_root / "supply-chain/storage-policy.json").write_text(json.dumps(policy), encoding="utf-8")
            with self.assertRaises(StoragePolicyError):
                load_policy(temp_root)


if __name__ == "__main__":
    unittest.main()
