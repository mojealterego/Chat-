import hashlib
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.firmware.triage import FirmwareTriageError, inspect_firmware, sha256_file


class FirmwareTriageTests(unittest.TestCase):
    def make_firmware(self, directory, data=b"firmware-data"):
        path = Path(directory) / "firmware.bin"
        path.write_bytes(data)
        return path

    def test_hashes_input_and_checks_exact_size(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_firmware(directory)
            digest, size = sha256_file(path, 1024)
        self.assertEqual(digest, hashlib.sha256(b"firmware-data").hexdigest())
        self.assertEqual(size, len(b"firmware-data"))

    def test_rejects_symlink_input(self):
        with tempfile.TemporaryDirectory() as directory:
            source = self.make_firmware(directory)
            link = Path(directory) / "link.bin"
            link.symlink_to(source)
            with self.assertRaises(FirmwareTriageError):
                sha256_file(link, 1024)

    def test_rejects_oversized_input(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_firmware(directory, b"x" * 2048)
            with self.assertRaises(FirmwareTriageError):
                sha256_file(path, 100)

    def test_does_not_run_if_binwalk_is_missing(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_firmware(directory)
            with patch("tools.firmware.triage.shutil.which", return_value=None):
                with self.assertRaises(FirmwareTriageError):
                    inspect_firmware(str(path))

    def test_invokes_binwalk_without_shell_or_extraction(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_firmware(directory)
            fake = type("Result", (), {"stdout": "MIPS little endian\n", "stderr": "", "returncode": 0})()
            with patch("tools.firmware.triage.shutil.which", return_value="/usr/bin/binwalk"), \
                 patch("tools.firmware.triage.subprocess.run", return_value=fake) as run:
                report = inspect_firmware(str(path))
        args, kwargs = run.call_args
        self.assertEqual(args[0][1:4], ["-B", "-q", "--"])
        self.assertFalse(kwargs["shell"])
        self.assertEqual(kwargs["timeout"], 60)
        self.assertTrue(report["mips_signature_lines"])
        self.assertFalse(report["extraction_performed"])
        self.assertFalse(report["exploit_executed"])


if __name__ == "__main__":
    unittest.main()
