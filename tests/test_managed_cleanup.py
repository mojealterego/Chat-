"""Regression tests for isolated, ownership-checked local cleanup."""
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "integrations/searchsploit/delete.sh"


class ManagedCleanupTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        self.version = "a" * 40
        self.root = self.home / ".local/share/chatplus/exploitdb"
        self.install = self.root / self.version
        self.install.mkdir(parents=True)
        self.marker = self.install / ".chatplus-exploitdb-commit"
        self.marker.write_text(self.version + "\n")
        self.wrapper = self.home / ".local/bin/searchsploit"
        self.wrapper.parent.mkdir(parents=True)
        self.wrapper.write_text(
            '# CHATPLUS-MANAGED-SEARCHSPLOIT\n'
            f'exec "{self.install}/searchsploit" "$@"\n'
        )

    def run_cleanup(self):
        return subprocess.run(["bash", str(SCRIPT)], env=dict(os.environ, HOME=str(self.home)),
                              capture_output=True, text=True, timeout=10)

    def test_owned_install_removed_unrelated_path_preserved(self):
        unrelated = self.root / "unmanaged"
        unrelated.mkdir()
        self.assertEqual(self.run_cleanup().returncode, 0)
        self.assertFalse(self.install.exists())
        self.assertFalse(self.wrapper.exists())
        self.assertTrue(unrelated.is_dir())
        self.assertEqual(self.run_cleanup().returncode, 0)

    def test_marker_mismatch_preserves_everything(self):
        self.marker.write_text("b" * 40 + "\n")
        self.assertNotEqual(self.run_cleanup().returncode, 0)
        self.assertTrue(self.install.exists())
        self.assertTrue(self.wrapper.exists())

    def test_wrapper_mismatch_preserves_everything(self):
        self.wrapper.write_text('# CHATPLUS-MANAGED-SEARCHSPLOIT\nexec "/other" "$@"\n')
        self.assertNotEqual(self.run_cleanup().returncode, 0)
        self.assertTrue(self.install.exists())
        self.assertTrue(self.wrapper.exists())

    def test_symlink_marker_preserves_target(self):
        target = self.home / "unrelated"
        target.write_text(self.version + "\n")
        self.marker.unlink()
        self.marker.symlink_to(target)
        self.assertNotEqual(self.run_cleanup().returncode, 0)
        self.assertTrue(target.is_file())
        self.assertTrue(self.install.exists())
        self.assertTrue(self.wrapper.exists())
